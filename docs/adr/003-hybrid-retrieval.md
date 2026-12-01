# ADR-003: Hybrid retrieval with Qdrant, RRF fusion and cross-encoder reranking

- **Status:** accepted
- **Date:** 2026-10-22

## Context
Questions about REN 1.000/2021 mix two styles: paraphrased ("can the utility cut my power without
warning?") and lexical, with exact terms, numbers and device labels ("prazo de religação",
"art. 362"). Pure dense retrieval misses exact terms; pure lexical retrieval misses paraphrases.
Everything must run on CPU, and CI runs without models.

## Decision
- **One model for both signals.** `BAAI/bge-m3` produces a dense vector (1024 dimensions,
  cosine) and lexical weights per token, stored as a Qdrant sparse vector. One forward pass per
  chunk gives both. No IDF modifier is applied to the sparse vector: the weights are learned.
- **Collection layout.** Named vectors `dense` and `sparse`. The payload is the whole chunk
  (`chunk_id`, `text`, `unit_ids`, `article_id`, `article_ids`, `doc_type`, `status`,
  `strategy`), with keyword indexes on `status` and `doc_type`. Point IDs are UUIDv5 of the
  `chunk_id`, so re-indexing is idempotent. There is one collection per chunking strategy:
  `<qdrant.collection>_<chunking.strategy>` (for example `ren1000_v1_structural`).
- **Modes** (`retrieval.mode`, overridable per call):
  - `dense` and `sparse`: one query on that vector, top `k_final`;
  - `hybrid`: two prefetches (`k_dense`, `k_sparse`) fused server-side by Qdrant with
    Reciprocal Rank Fusion (`FusionQuery(RRF)`), top `k_final`. RRF ties often and Qdrant has no
    stable tie order, so every fused candidate is fetched and sorted by score, then chunk ID,
    before the cut (2026-12-01; found when two runs gave different `hybrid` ablation numbers);
  - `hybrid+rerank`: the hybrid pool of `k_candidates` (20) is rescored by the cross-encoder
    `BAAI/bge-reranker-v2-m3` (normalized scores), top `k_final` (5).
- **Default filter.** `status != revoked` and `doc_type == norm`, applied to every prefetch and to
  the final query. `include_revoked` and `include_annexes` lift each condition.
- **Token limits.** `embedding.max_length` and `embedding.rerank_max_length` are 2048 tokens.
  The longest structural chunk is about 4k characters, so nothing is truncated. The reranker's
  library default (512) would cut most long chunks.
- **Pinned, offline models.** `models.embedding_revision` and `models.reranker_revision` are
  Hub commit hashes; config validation rejects branches, tags and short hashes. Models are
  loaded only from the local cache at those revisions (`retrieval/hub.py`, `local_files_only`),
  and a missing model is a clear error that points to `make models`, the one networked step.
  `make index`, `make query` and `make eval` also export `HF_HUB_OFFLINE=1`. The embedding
  revision is part of `index_config_hash` and of the embedding cache key, because a Hub update
  would otherwise change the vectors silently. The reranker revision is not part of the index
  stamp, since it only acts at query time; it is part of the full `config_hash`.
- **Embedding cache.** Document embeddings are cached in SQLite (`data/cache/embeddings.sqlite`,
  not versioned), keyed by SHA-256 of model ID, `max_length` and chunk text. Re-indexing after a
  chunking change only embeds the chunks whose text changed. Queries are not cached.
- **Reranker scoring and cache** (decisions 49 and 50). `BGEReranker` loads the model through
  FlagEmbedding but scores with its own loop: pairs sorted by length, padded per batch, under
  `torch.inference_mode`. `FlagReranker.compute_score` runs its first batch, the longest pairs,
  once more to probe the batch size; the own loop skips that probe and gives the same normalized
  scores (sigmoid of the logits). `embedding.rerank_batch_size` is 1, separate from the embedding
  batch size: with one pair per batch nothing is padded, which was the fastest setting on this CPU.
  The diagnosis is `scripts/diagnose_reranker.py`; its measurements are in the PR, not here.
  Scores are cached in SQLite (`data/cache/rerank.sqlite`, not versioned), keyed by SHA-256 of
  reranker ID, revision, `rerank_max_length`, query and chunk text, so evaluation reruns and
  ablations over the same pool skip the cross-encoder.
- **Index provenance.** `make index` stamps the collection metadata with `corpus_sha256` (of the
  extract), `parser_version` and `index_config_hash`. Before that, it checks that
  `data/processed` was produced from the current extract and parser. `Retriever(...,
  expected=...)` and the query CLI raise `IndexMismatchError` before loading any model when a
  field differs, or when the collection is missing or has no stamp. `index_config_hash` covers
  only what changes the stored points: collection, chunking, embedding model and revision, and
  `embedding.max_length`. Retrieval mode and k values are query-time choices, so the phase 5
  retrieval ablations share one index instead of failing the check.
- **Testing without models.** `HashEmbedder` (hashed bag of words) and `OverlapReranker` (word
  overlap) implement the same protocols. CI runs every mode against Qdrant `:memory:` with them.
  Real models are loaded lazily, so CI never imports FlagEmbedding or torch. The fakes are not
  selectable through config: the indexing and query entry points always build the bge models,
  and only tests instantiate the fakes.

## Alternatives considered
- **Client-side fusion.** It works, but Qdrant's native RRF is one round trip and has no code to
  get wrong.
- **BM25 sparse vectors (FastEmbed) next to bge-m3 dense.** That is a second model and a
  tokenizer to maintain. The bge-m3 lexical weights fill the same role and stay in one pass.
- **ColBERT vectors from bge-m3.** They are much larger on disk and in memory; the reranker
  already gives late-interaction quality on the top 20.

## Consequences
- Comparing modes in the phase 5 ablation needs only a config change, not re-indexing.
- `k_candidates` bounds reranking latency on CPU (20 pairs per query).
- Payload indexes have no effect in Qdrant `:memory:`; the filters still work there, only without
  the index.
