# Single source of tasks. Recipes avoid shell-specific syntax so they run from
# PowerShell/cmd, Git Bash and CI alike.
.DEFAULT_GOAL := help
UV ?= uv

.PHONY: help setup setup-ml lint format test smoke qdrant-up qdrant-down extract fixtures ingest models index query llm-server ask draft-brief draft-add validate-dataset generator-pilot serve eval calibration judge-variance eval-gate

help: ## List available targets
	@$(UV) run --no-sync python scripts/make_help.py $(MAKEFILE_LIST)

setup: ## Create .venv (Python 3.12) and install dev deps + pre-commit hooks
	$(UV) sync
	$(UV) run pre-commit install

setup-ml: ## Install heavy local groups (CPU torch, embeddings, eval, demo)
	$(UV) sync --all-groups

lint: ## Ruff lint + format check
	$(UV) run ruff check .
	$(UV) run ruff format --check .

format: ## Apply ruff fixes and formatting
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

test: ## Unit tests (no network, no models)
	$(UV) run pytest

smoke: ## Networked smoke tests (needs .env keys)
	$(UV) run pytest -m smoke tests/smoke

qdrant-up: ## Start Qdrant in Docker
	docker compose up -d qdrant

qdrant-down: ## Stop Qdrant
	docker compose down

extract: ## Regenerate the versioned law-content extract from data/raw/ren1000.html
	$(UV) run python -m aneel_rag.ingest.extract_law_content

fixtures: ## Re-cut the real HTML test fixtures from the extract
	$(UV) run python scripts/cut_fixtures.py

ingest: ## Parse the corpus into data/processed (units, manifest, report)
	$(UV) run python -m aneel_rag.ingest

# Model loads read only the local cache at the pinned revisions; this also stops
# transformers/huggingface_hub from re-checking metadata on the Hub on every call.
index query ask smoke eval: export HF_HUB_OFFLINE := 1

models: ## Download the pinned embedding and reranker models once (needs network)
	$(UV) run python -m aneel_rag.retrieval.hub

index: ## Chunk, embed and index into Qdrant [OVERLAY=config/ablations/fixed_chunking.yaml] (offline)
	$(UV) run python -m aneel_rag.retrieval.index $(if $(OVERLAY),--overlay $(OVERLAY))

query: ## Inspect retrieval: make query Q="pergunta" [MODE=hybrid+rerank] (offline)
	$(UV) run python -m aneel_rag.retrieval.query "$(Q)" $(if $(MODE),--mode $(MODE))

llm-server: ## Verify the pinned GGUF and llama.cpp build, then run llama-server (ADR-008)
	$(UV) run python -m aneel_rag.llm.server

ask: ## Answer with validated citations: make ask Q="pergunta" (offline models, needs .env LLM key)
	$(UV) run python -m aneel_rag.graph "$(Q)"

draft-brief: ## Seeded sample for a question batch: make draft-brief BATCH=1 (writes eval/drafts/)
	$(UV) run python -m eval.draft_questions brief --batch $(BATCH)

draft-add: ## Add eval/drafts/batch-N.jsonl to the dataset as drafts: make draft-add BATCH=1
	$(UV) run python -m eval.draft_questions add --batch $(BATCH)

generator-pilot: ## Compare local generator candidates of config/pilots/generator.yaml (writes eval/reports)
	$(UV) run python -m eval.generator_pilot

validate-dataset: ## Check eval/dataset.jsonl against the schema and the parsed corpus
	$(UV) run python -m eval.validate_dataset

serve: ## Run the API (phase 6)
	$(UV) run uvicorn aneel_rag.api.app:app --reload

eval: ## Ablations + full graph on validated items, writes eval/reports [ARGS="--judge --skip-ablations"]
	$(UV) run python -m eval.run_eval $(ARGS)

calibration: ## Draft eval/judge_calibration.jsonl from the latest eval report (human labels)
	$(UV) run python -m eval.make_calibration

judge-variance: ## Repeat the judge's faithfulness on the calibration set, writes eval/reports (decision 74)
	$(UV) run python -m eval.judge_variance

eval-gate: ## Fail if the current config's report misses eval/thresholds.yaml (fails while empty)
	$(UV) run python -m eval.gate
