# aneel-regulatory-rag

Question answering over **ANEEL Normative Resolution No. 1,000/2021** (compiled text, Brazilian Portuguese)
where every answer cites the article/paragraph/item it comes from, and the system abstains when the
norm does not answer the question.

> **Personal project.** Built for learning and as a portfolio piece. It has no relation to any
> employer or client and uses only the public text of the norm.

## The problem

REN 1,000/2021 sets the rules of electricity distribution in Brazil: connection, billing,
suspension, reconnection, deadlines, compensation. It has hundreds of articles plus annexes, and it
has been amended many times since 2021. A plain chatbot over it fails in two ways that matter in
regulation: it answers from memory with wording the norm does not contain, and it answers questions
the norm does not cover. This project treats both as defects:

- an answer is accepted only if every claim carries a citation `{unit_id, quote}` whose quote is a
  verbatim passage of the cited device, checked deterministically;
- when the retrieved excerpts do not answer the question, or the citations fail, the system
  abstains and shows the closest excerpts instead of guessing;
- every number about quality comes from a dated evaluation report on human-validated questions.

## Architecture

```mermaid
flowchart LR
    subgraph offline["Offline (make ingest, make index)"]
        HTML["leis.org extract<br/>data/raw/"] --> Parser["Structural parser<br/>units.jsonl"]
        Parser --> Chunker["Structural chunking"]
        Chunker --> Embed["bge-m3<br/>dense + lexical vectors"]
        Embed --> Qdrant[("Qdrant")]
    end
    subgraph graph["Answer graph (LangGraph, make ask)"]
        Q(["Question"]) --> Retrieve["retrieve<br/>hybrid RRF, top 20"]
        Retrieve --> Rerank["rerank<br/>bge-reranker-v2-m3, top 5"]
        Rerank --> Grade{"grade_context<br/>enough?"}
        Grade -- yes --> Generate["generate<br/>Qwen3.6-35B-A3B, llama.cpp"]
        Grade -- no --> Abstain["abstain<br/>closest excerpts"]
        Generate --> Validate{"validate_citations<br/>verbatim quotes"}
        Validate -- valid --> Answer(["Answer + citations"])
        Validate -- "invalid, 1 retry" --> Generate
        Validate -- "still invalid" --> Abstain
    end
    Qdrant --> Retrieve
    subgraph evaluation["Evaluation (make eval)"]
        Dataset["Validated dataset"] --> Runner["Ablations + full graph"]
        Runner --> Judge["RAGAS judge<br/>calibrated on human labels"]
        Judge --> Report["eval/reports/"]
        Report --> Gate["make eval-gate"]
    end
```

Retrieval, reranking and validation run on CPU; the generator runs locally through llama.cpp with
partial GPU offload. Answering needs no network: models are pinned and loaded offline. The
evaluation judge is the only remote call, and only with `make eval ARGS="--judge"`.

## Design decisions

| ADR | Decision |
|---|---|
| [ADR-001](docs/adr/001-dependency-manager.md) | uv as dependency and environment manager, Python 3.12 |
| [ADR-002](docs/adr/002-html-structural-parsing-and-deep-links.md) | Structural parsing of the official HTML into citable devices, and deep links via URL text fragments |
| [ADR-003](docs/adr/003-hybrid-retrieval.md) | Hybrid retrieval in Qdrant (dense + lexical, RRF) with cross-encoder reranking, pinned models, index provenance |
| [ADR-004](docs/adr/004-citation-validation-and-abstention.md) | Deterministic citation validation and abstention |
| [ADR-005](docs/adr/005-ci-and-evaluation.md) | Lightweight CI; full evaluation, judge calibration and the regression gate run locally |
| [ADR-006](docs/adr/006-llm-provider.md) | Generator and judge behind one OpenAI-compatible interface |
| [ADR-007](docs/adr/007-evaluation-dataset-authoring.md) | Evaluation questions written from seeded samples, counted only after human validation |
| [ADR-008](docs/adr/008-local-generator.md) | Local generator (Qwen3.6-35B-A3B on llama.cpp), chosen by a pilot and pinned by GGUF SHA-256 |

The full plan and every decision taken outside it are in [docs/PLAN.md](docs/PLAN.md) (PT-BR).

## Quick start

Requires [uv](https://docs.astral.sh/uv/), GNU make and Docker.

```bash
cp .env.example .env      # secrets and endpoints only; the judge key is needed only for --judge
make setup                # .venv with Python 3.12 + dev tools + pre-commit hooks
make test
make qdrant-up
```

Run `make help` for every task. The end-to-end path is `make ingest`, `make setup-ml`,
`make models`, `make index`, `make llm-server` (own terminal), then `make ask Q="…"`.

## Ingestion

```bash
make ingest     # data/raw/ren1000_law_content.html -> data/processed/
```

The parser reads only the versioned extract of the norm and writes `units.jsonl` (one citable
device per line: caput, §, inciso, alínea or annex piece, with status `active | amended | added |
revoked`, amending acts and validity notes), `manifest.json` (corpus SHA-256, preamble, footer) and
`ingest_report.md`, which reconciles every output count with the raw HTML and lists the defects of
the official text it had to handle. Superseded (struck-through) wording is dropped; revoked
devices are kept but excluded from retrieval by default.

`make extract` regenerates the extract from a manual snapshot of the leis.org page
(`data/raw/ren1000.html`, not versioned), and `make fixtures` re-cuts the test fixtures from it.

## Indexing and retrieval

```bash
make setup-ml   # CPU torch + FlagEmbedding (local only, not used in CI)
make models     # one-time download of the pinned model revisions (the only networked step)
make qdrant-up
make index      # chunks data/processed/units.jsonl, embeds with bge-m3 and loads Qdrant
make query Q="prazo para religação" MODE=hybrid+rerank
```

Chunks are structural: one per article, with long articles split along the device tree and every
piece repeating the heading path and the caput. Art. 2, the list of definitions, gets one chunk
per inciso ([ADR-002](docs/adr/002-html-structural-parsing-and-deep-links.md)).
Retrieval has four modes: `dense`, `sparse`, `hybrid` (Qdrant RRF over the bge-m3 dense and
lexical vectors) and `hybrid+rerank` (bge-reranker-v2-m3 over the top 20). Revoked devices and
annexes are excluded by default; `--include-revoked` and `--include-annexes` lift the filters
([ADR-003](docs/adr/003-hybrid-retrieval.md)). Models are pinned to Hub commits
in `config/default.yaml` and loaded offline from the local cache after `make models`. Document
embeddings and reranker scores are cached in `data/cache/`, and every index is stamped with the
corpus, parser and index config it was built from, so a stale index is refused.

## Answering

```bash
make llm-server   # in its own terminal: checks the pinned GGUF and llama.cpp build, then serves it
make ask Q="Qual o prazo de religação após a suspensão por falta de pagamento?"
```

A LangGraph pipeline retrieves and reranks, asks the generator (Qwen3.6-35B-A3B, local) whether the
excerpts answer the question, and only then generates an answer with citations
`{unit_id, quote}`. Every citation is checked deterministically: the unit must be among those
retrieved, and the quote (20 to 300 characters) must be a verbatim passage of that unit's text
after normalizing case, spacing, quotes and dashes. Citing an article for a passage of one of its
paragraphs is accepted but flagged `imprecise`. A failed check gets one retry with the errors;
after that, or when the excerpts are not enough, the system abstains and shows the three closest
excerpts ([ADR-004](docs/adr/004-citation-validation-and-abstention.md)). An API error is
reported as an error, never as an abstention.

The model endpoint is a config switch between a hosted endpoint and a local llama.cpp server
([ADR-006](docs/adr/006-llm-provider.md)). The generator runs locally: the GGUF file, its
SHA-256, the quantization and the llama.cpp build are pinned in `config/default.yaml`, and
`make llm-server` refuses to start on any mismatch ([ADR-008](docs/adr/008-local-generator.md)).
Download the GGUF named there into `GGUF_DIR` and point `LLAMA_SERVER_BIN` to the llama.cpp
build, both in `.env`.

Each citation shows the device ID and the quoted text, plus a link to the official ANEEL page
(leis.org) using a URL text fragment. The passage is highlighted only in Chromium-based browsers
when opened inside a browser that already has the page loaded; a link opened cold goes through the
site's bot challenge and lands at the top of the page. In that case, press Enter in the address
bar to apply the fragment again. The device ID and the quote are the citation; the link is a
convenience ([ADR-002](docs/adr/002-html-structural-parsing-and-deep-links.md)).

## Evaluation dataset

`eval/dataset.jsonl` holds 110 validated questions in PT-BR: 46 single-article facts (16 of them
definitions from Art. 2), 20 multi-article, 20 deadlines or values, and 24 questions the norm does
not answer (near misses and concepts it does not define). Candidates were written by Claude Code
from seeded, stratified samples of the norm and entered as drafts; only questions a human marks
`validated` count in metrics ([ADR-007](docs/adr/007-evaluation-dataset-authoring.md),
[validation guide](eval/VALIDATION_GUIDE.md)).

```bash
make draft-brief BATCH=1   # seeded sample for a batch (eval/drafts/, not versioned)
make draft-add BATCH=1     # add eval/drafts/batch-1.jsonl as drafts
make validate-dataset      # schema, unit IDs against the corpus, counts by status
```

## Evaluation

```bash
make index OVERLAY=config/ablations/fixed_chunking.yaml   # once: collection for the chunking ablation
make eval                  # ablations + full graph on validated items (starts its own llama-server)
make eval ARGS="--judge"   # also RAGAS faithfulness and answer relevancy (judge endpoint in .env)
make calibration           # draft eval/judge_calibration.jsonl for human faithfulness labels
make judge-variance        # repeat the judge on the calibration items to measure its variation
make eval-gate             # compare the current config's report with eval/thresholds.yaml
```

Only validated questions count. Retrieval is measured per ablation without any LLM: recall@k and
MRR at article level (main) and unit level, plus the recall of the candidate pool the reranker
reorders. The ablations are overlays in `config/ablations/` (dense, hybrid, hybrid+rerank, fixed
chunking, reranker truncated at 512 tokens, 10 reranker candidates). The full graph runs only on
the main config and reports abstention accuracy on unanswerable questions, the false abstention
rate, and the share of valid, imprecise and invalid citations. Answers are cached per config hash
and question, so an interrupted run resumes, and the runner waits for the GPU to cool between
questions.

RAGAS uses the pinned judge (`nvidia/nemotron-3-ultra-550b-a55b` on NVIDIA's free endpoint, paced
to its rate limit) with a file cache per judged answer. The judge reads the same excerpt section
as the generator, and faithfulness splits answers into claims with `prompts/judge_statements.md`,
which keeps each claim's conditions. The judge is calibrated against human faithfulness labels in
`eval/judge_calibration.jsonl` ([ADR-005](docs/adr/005-ci-and-evaluation.md)).

Reports are written to `eval/reports/<date>_<git sha>_<config hash>.{md,json}` with the corpus
SHA-256, model pins and library versions. The gate reads the newest full report of the current
config hash and checks it against `eval/thresholds.yaml`: regression limits set a little below the
reference report, with faithfulness included, so it passes only on a report run with `--judge`.

## Results

All numbers below come from the reference report
[2026-12-10_6d4d6ce_1797da173f2e.md](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) (110
validated questions, corpus snapshot of 2026-11-12, local generator), except the judge variation,
which comes from
[2026-12-10_9b94254_1797da173f2e_judge-variance.md](eval/reports/2026-12-10_9b94254_1797da173f2e_judge-variance.md).

**Retrieval** (86 answerable questions, top 5, no LLM):

| Variant | Article recall@5 | Article MRR | Unit recall@5 | Report |
|---|---|---|---|---|
| dense | 88.6% | 0.781 | 88.7% | [report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) |
| hybrid | 90.3% | 0.787 | 90.5% | [report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) |
| **hybrid+rerank (main)** | **94.4%** | **0.891** | **94.5%** | [report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) |
| fixed-size chunks + rerank | 94.4% | 0.902 | 92.0% | [report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) |
| rerank truncated at 512 tokens | 94.4% | 0.880 | 94.5% | [report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) |
| 10 reranker candidates | 93.2% | 0.892 | 93.4% | [report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md) |

Fixed windows touch several articles and count as a hit for all of them, which favours that
variant at article level; unit level is the fairer comparison. The reranker matters most on
multi-article questions.

**Full pipeline** (main configuration):

- Abstention on questions the norm does not answer: 100.0% correct (n=24) ([report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md)).
- False abstention on answerable questions: 4.7% (n=86) ([report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md)).
- Answerable questions answered citing an expected device: 91.9% ([report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md)).
- Citations that pass validation: 99.1% valid, 0.9% invalid ([report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md)).

**LLM judge** (RAGAS, 82 answered questions):

- Faithfulness 0.929; answer relevancy 0.773, indicative only, since it has no human calibration ([report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md)).
- Judge-human agreement on 40 labels: accuracy 92.5%, Cohen's kappa 0.839, 95% bootstrap interval 0.635 to 1.000 ([report](eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md)).
- Repeating the judge five times, kappa per run ranges from 0.789 to 0.890 ([report](eval/reports/2026-12-10_9b94254_1797da173f2e_judge-variance.md)).

## Limitations

- **Not the official publication.** leis.org is ANEEL's official legislation platform, but the
  compiled text does not replace the publication in the Diário Oficial da União.
- **Dated snapshot.** The corpus is a manual snapshot; its date, last annotated amending act and
  SHA-256 hashes are in [data/raw/SOURCE.md](data/raw/SOURCE.md). Later amendments are not covered
  until the snapshot is refreshed and re-indexed.
- **Figures and formulas are missing.** Images in the official text (formulas, tables drawn as
  pictures) carry content that is not in the extracted text.
- **Heuristic parser.** §, inciso and alínea boundaries are recovered from line breaks and labels;
  the defects found in the official text are handled and listed in `ingest_report.md`, but new
  amendments may bring new ones.
- **Annexes are indexed but outside the dataset**, so their retrieval quality is not measured.
- **Small dataset.** 110 questions, written from seeded samples and validated by one person; the
  numbers have wide uncertainty and slices (e.g. definitions) are smaller still.
- **LLM judge.** Faithfulness depends on a remote judge on a free endpoint that may change or
  disappear; its agreement was measured against one person's labels, and its verdicts vary between
  calls. Answer relevancy has no human calibration.
- **Known failures.** Some definitions are still missed by retrieval or answered with an invalid
  citation and then abstained; the per-question table of the reference report lists them.
- **Local hardware.** The generator needs a llama.cpp build and a GPU-capable machine; answers are
  slow on a laptop, and the reranker on CPU is too slow for interactive use at scale.
- **Deep links** highlight the passage only in Chromium with the page already loaded (see above).

## Layout

| Path | Purpose |
|---|---|
| `src/aneel_rag/` | Package: ingest, chunking, retrieval, graph, llm, config (`api` and `observability` are placeholders for the optional phase 6) |
| `config/` | All result-affecting parameters, ablation overlays and eval settings (`.env` holds only secrets/endpoints) |
| `prompts/` | Versioned prompt templates (part of the config hash) |
| `data/raw/SOURCE.md` | Corpus provenance and SHA-256 hashes |
| `eval/` | Dataset, judge calibration, metrics, runner, gate and dated reports |
| `docs/adr/` | Architecture decision records |
| `docs/PLAN.md` | Approved plan, status and decisions (PT-BR) |

## Sobre (PT-BR)

Projeto pessoal de perguntas e respostas sobre a REN ANEEL nº 1.000/2021, no texto compilado da
plataforma oficial de legislação da ANEEL (leis.org). Toda resposta cita o dispositivo de origem
(artigo, parágrafo, inciso ou alínea) com um trecho literal, conferido de forma determinística, e
o sistema se abstém quando a norma não responde à pergunta. A busca é híbrida (vetores densos e
léxicos com reranker), o gerador roda localmente via llama.cpp, e a avaliação usa perguntas
validadas por humano, com relatórios datados e um juiz LLM calibrado contra rótulos humanos. O
texto compilado não substitui a publicação no Diário Oficial da União. Sem relação com empregador
ou cliente; usa apenas o texto público da norma.
