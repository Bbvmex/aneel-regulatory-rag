import pytest
import yaml
from pydantic import ValidationError

from aneel_rag.config import AppConfig, config_hash, load_config, load_prompt
from aneel_rag.config.settings import DEFAULT_CONFIG


def _raw() -> dict:
    with open(DEFAULT_CONFIG, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_default_config_loads():
    cfg = load_config()
    assert cfg.retrieval.mode in {"dense", "sparse", "hybrid", "hybrid+rerank"}
    assert cfg.citations.min_quote_chars < cfg.citations.max_quote_chars


@pytest.mark.parametrize("role", ["generator", "judge"])
def test_latest_alias_rejected(role):
    raw = _raw()
    raw["models"][role] = "gemini-flash-latest"
    with pytest.raises(ValidationError, match="not allowed"):
        AppConfig.model_validate(raw)


@pytest.mark.parametrize("field", ["embedding_revision", "reranker_revision"])
@pytest.mark.parametrize("value", ["main", "5617a9f6", "v1.0"])
def test_hub_revision_must_be_a_commit_hash(field, value):
    raw = _raw()
    raw["models"][field] = value
    with pytest.raises(ValidationError, match="commit hash"):
        AppConfig.model_validate(raw)


def test_unknown_key_rejected():
    raw = _raw()
    raw["retrieval"]["k_typo"] = 3
    with pytest.raises(ValidationError):
        AppConfig.model_validate(raw)


def test_config_hash_is_stable_and_sensitive():
    raw = _raw()
    base = config_hash(AppConfig.model_validate(raw))
    assert base == config_hash(AppConfig.model_validate(_raw()))
    raw["retrieval"]["k_final"] += 1
    assert config_hash(AppConfig.model_validate(raw)) != base


def test_config_hash_ignores_the_judge():
    raw = _raw()
    base = config_hash(AppConfig.model_validate(raw))
    raw["models"]["judge"] = "another-judge-model"
    assert config_hash(AppConfig.model_validate(raw)) == base


def test_config_hash_covers_prompt_contents(tmp_path):
    cfg = load_config()
    prompt = tmp_path / "generate.md"
    prompt.write_text(load_prompt(cfg, "generate"), encoding="utf-8")
    copy = cfg.model_copy(update={"prompts": cfg.prompts.model_copy(update={"generate": prompt})})
    before = config_hash(copy)
    prompt.write_text("changed", encoding="utf-8")
    assert config_hash(copy) != before


@pytest.mark.parametrize(
    ("field", "value", "match"),
    [
        ("gguf_sha256", "abc", "hex digest"),
        ("gguf_sha256", "A" * 64, "hex digest"),
        ("llama_cpp_build", "v0.9.0", "build tag"),
        ("llama_cpp_build", "latest", "build tag"),
    ],
)
def test_local_llm_pins_are_exact(field, value, match):
    raw = _raw()
    raw["local_llm"][field] = value
    with pytest.raises(ValidationError, match=match):
        AppConfig.model_validate(raw)
