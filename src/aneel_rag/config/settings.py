import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "default.yaml"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class CorpusConfig(_Strict):
    path: Path
    url: str
    fragment_min_words: int = 6


class ModelsConfig(_Strict):
    generator: str
    judge: str
    embedding: str
    embedding_revision: str
    reranker: str
    reranker_revision: str

    @field_validator("embedding_revision", "reranker_revision")
    @classmethod
    def _commit_hash(cls, value: str) -> str:
        # A branch or tag ("main") moves when the Hub repo is updated; only a commit is fixed.
        if not re.fullmatch(r"[0-9a-f]{40}", value):
            raise ValueError(f"revision '{value}' must be a full 40-character commit hash")
        return value

    @field_validator("generator", "judge")
    @classmethod
    def _pinned_id(cls, value: str) -> str:
        # Floating aliases would silently change results between runs.
        if value.endswith("-latest"):
            raise ValueError(f"model alias '{value}' is not allowed; pin an exact model ID")
        return value


class EmbeddingConfig(_Strict):
    batch_size: int
    max_length: int
    rerank_max_length: int
    rerank_batch_size: int


class QdrantConfig(_Strict):
    collection: str


class RetrievalConfig(_Strict):
    mode: Literal["dense", "sparse", "hybrid", "hybrid+rerank"]
    k_dense: int
    k_sparse: int
    k_candidates: int
    k_final: int
    include_revoked: bool = False
    include_annexes: bool = False


class ChunkingConfig(_Strict):
    strategy: Literal["structural", "fixed"]
    max_chars: int
    per_inciso_articles: list[str]
    fixed_size: int
    fixed_overlap: int


class LLMConfig(_Strict):
    provider: Literal["gemini", "local"]
    structured_output: Literal["json_schema", "json_mode"]
    max_parse_retries: int
    max_retries: int
    timeout_s: float


class LocalLLMConfig(_Strict):
    """llama.cpp generator, pinned by file hash and server build (decision 48, ADR-008)."""

    gguf_repo: str
    gguf_file: str
    gguf_sha256: str
    quantization: str
    llama_cpp_build: str
    ctx_size: int
    threads: int
    flash_attn: Literal["on", "off", "auto"]
    fit_target_mib: int  # VRAM left free when --fit sizes the GPU offload
    reasoning: Literal["on", "off"]

    @field_validator("gguf_sha256")
    @classmethod
    def _sha256(cls, value: str) -> str:
        if not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError("gguf_sha256 must be a 64-character lowercase hex digest")
        return value

    @field_validator("llama_cpp_build")
    @classmethod
    def _build(cls, value: str) -> str:
        # Release names (v0.9.0) are not printed by --version; the build number is.
        if not re.fullmatch(r"b\d+", value):
            raise ValueError(f"llama_cpp_build '{value}' must be a build tag such as b12110")
        return value


class GenerationConfig(_Strict):
    temperature: float
    max_citation_retries: int


class CitationsConfig(_Strict):
    min_quote_chars: int
    max_quote_chars: int


class AbstentionConfig(_Strict):
    message: str
    n_snippets: int


class PromptsConfig(_Strict):
    grade_context: Path
    generate: Path


class AppConfig(_Strict):
    corpus: CorpusConfig
    models: ModelsConfig
    embedding: EmbeddingConfig
    qdrant: QdrantConfig
    retrieval: RetrievalConfig
    chunking: ChunkingConfig
    llm: LLMConfig
    local_llm: LocalLLMConfig
    generation: GenerationConfig
    citations: CitationsConfig
    abstention: AbstentionConfig
    prompts: PromptsConfig


class Secrets(BaseSettings):
    """Secrets and endpoints from the environment / .env; never part of the config hash."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    llm_base_url: str = ""
    llm_api_key: str = ""
    judge_base_url: str = ""
    judge_api_key: str = ""
    local_llm_base_url: str = ""
    llama_server_bin: str = "llama-server"  # machine paths for `make llm-server`
    gguf_dir: str = "data/models"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    langfuse_enabled: bool = False
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = ""
    log_level: str = "INFO"


def deep_merge(base: dict, overlay: dict) -> dict:
    merged = dict(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(
    path: Path | str = DEFAULT_CONFIG, overlays: tuple[Path | str, ...] = ()
) -> AppConfig:
    """Overlays (e.g. config/ablations/*.yaml) override only the keys they set."""
    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    for overlay in overlays:
        with open(_resolve(Path(overlay)), encoding="utf-8") as fh:
            data = deep_merge(data, yaml.safe_load(fh) or {})
    return AppConfig.model_validate(data)


@lru_cache
def get_secrets() -> Secrets:
    return Secrets()


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else PROJECT_ROOT / path


def load_prompt(cfg: AppConfig, name: str) -> str:
    return _resolve(getattr(cfg.prompts, name)).read_text(encoding="utf-8")


def config_hash(cfg: AppConfig, length: int = 12) -> str:
    """Resolved config plus prompt contents and corpus: editing a prompt changes the hash."""
    config = cfg.model_dump(mode="json")
    # The judge only scores answers: it changes neither retrieval nor generation, its cache is
    # keyed by its own ID and every report records it. Swapping it must not void the answers.
    config["models"].pop("judge", None)
    payload = {
        "config": config,
        "prompts": {
            name: hashlib.sha256(load_prompt(cfg, name).encode("utf-8")).hexdigest()
            for name in PromptsConfig.model_fields
        },
        "corpus_sha256": corpus_sha256(cfg),
    }
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:length]


def file_sha256(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def corpus_sha256(cfg: AppConfig) -> str:
    return file_sha256(_resolve(cfg.corpus.path))
