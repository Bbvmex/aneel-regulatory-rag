# ADR-006: LLM provider behind one OpenAI-compatible interface

- **Status:** accepted
- **Date:** 2026-10-23

## Context
The generator is Gemini today, and phase 8 compares it with a local llama.cpp server. Both expose
an OpenAI-compatible chat API. The graph needs structured output (a context grade and an answer
with citations), and OpenAI-compatible servers differ in what `response_format` they accept. The
judge for phase 5 must stay fixed while the generator changes, or the comparison would be void.

## Decision
- **Factory.** `llm/factory.py` has `get_chat_model(role, cfg)`, with `role` either `generator`
  or `judge`, returning `ChatOpenAI(model, base_url, api_key, temperature, timeout, max_retries)`.
  The model ID comes from `config/*.yaml` (`models.generator`, `models.judge`); endpoints and keys
  come from `.env` only.
- **Provider switch.** `llm.provider` (`gemini | local`) selects the generator endpoint:
  `LLM_BASE_URL` and `LLM_API_KEY`, or `LOCAL_LLM_BASE_URL` with a placeholder key, since
  llama.cpp ignores it but the client requires one. The judge always uses `JUDGE_BASE_URL` and
  `JUDGE_API_KEY`, whatever the provider. A missing endpoint or key fails with a message pointing
  to `.env.example`.
- **Protocol.** The graph depends on `LLMProvider.structured(system, user, schema) -> schema`,
  not on LangChain. `ChatProvider` implements it over a chat model; `ScriptedProvider` replays
  queued replies, for tests only (it is not selectable through config).
- **Structured output.** `llm.structured_output: json_schema` sends the Pydantic schema as
  `response_format`. If the server rejects it with HTTP 400, the provider switches to `json_mode`
  for the rest of the run, putting the JSON Schema in the system prompt. Either way the reply is
  validated with Pydantic. An invalid reply is sent back with the parse error, up to
  `llm.max_parse_retries` (1) times, then `StructuredOutputError` is raised. These parse retries
  are separate from the citation retry of the graph (ADR-004).
- **Transient errors.** HTTP 429 and 5xx are retried by the OpenAI client with exponential
  backoff, `llm.max_retries` (3) times. The CLI reports a remaining failure as an error and does
  not turn it into an abstention: an abstention means the norm does not answer the question, not
  that the API was down.
- **Models.** The generator was `gemini-3.8-flash` (GA, fixed ID), also used by `grade_context`
  in the MVP; since phase 5 it is a local llama.cpp model (ADR-008). The judge was `gemini-3.1-pro-preview`, the only Pro
  tier (no stable Pro existed); it was `gemini-3.1-flash-lite` (GA, fixed ID) from 2026-12-01, `gemini-3.6-flash` from
  2026-12-08, and since 2026-12-09 it is `nvidia/nemotron-3-ultra-550b-a55b` on NVIDIA's OpenAI-compatible endpoint, because the free tier gives the Pro preview a quota of 0 and
  returns HTTP 503 on judge-sized prompts for some Flash models (see "Judge swap" below). Risk: a provider can
  change behavior or withdraw a model. Mitigations: the judge cache is keyed by `judge_model_id`, the judge is calibrated against human
  labels, the ID is written in every report, and `make smoke` fails when the endpoint no longer
  serves a configured model. **`-latest` aliases are forbidden**: `settings.py` rejects any
  generator or judge ID ending in `-latest` (tested).
- **Temperature** is `generation.temperature` (0) for both roles.

### Judge swap (2026-11-30)
- A probe of the free tier returned HTTP 429 with `limit: 0` for `gemini-3.1-pro-preview`
  (requests per day, requests per minute and input tokens): the Pro preview is not part of the
  free tier, so waiting for the quota to reset would never unblock it.
- `gemini-3.8-flash` replaces it: GA with a fixed ID, the newest Flash, and already vetted here as
  the MVP generator. The generator is now a local Qwen model (ADR-008), so the judge does not
  grade its own model family. The probe saw HTTP 503 (high demand), not 429, so Flash has quota;
  the client retries 5xx, and the judge cache lets an interrupted run resume.
- Not chosen: `gemini-4-*` codenames, which carry no description or dated version (one answered,
  the others also have a free quota of 0); `gemini-2.5-*`, no longer served to new users.
- A Flash judge is weaker than a Pro one. The judge-human calibration measures how much that
  matters, and a later swap to a Pro tier would again be a new judge with a fresh cache.
- `config_hash` no longer covers `models.judge`: the judge changes neither retrieval nor answers,
  its cache is keyed by its ID, and every report records it. Swapping it keeps the answer cache.
- **Second swap (2026-12-01): `gemini-3.1-flash-lite`.** Short prompts reached
  `gemini-3.8-flash`, but every judge-sized prompt (about 11k characters) got HTTP 503 from it and
  from `gemini-3.5-flash`, across two days and several hours. `gemini-3.1-flash-lite` (GA, fixed
  ID) answered the same prompt. It is the weakest of the three as a judge; the calibration against
  human labels is what says whether its scores can be trusted. Paying for a stronger judge is
  ruled out: the project has a permanent zero-spending rule (decision 61).
- **Third swap (2026-12-08): `gemini-3.6-flash`.** `gemini-3.1-flash-lite` returned HTTP 503 on
  every judge call from 2026-12-03 to 2026-12-08. A probe sent one judge-sized prompt to each
  free model with a fixed ID: `gemini-3.6-flash`, `gemini-3.5-flash`, `gemini-3.5-flash-lite` and
  `gemini-3-flash-preview` answered; `gemini-3.1-flash-lite`, `gemini-3.7-flash`,
  `gemini-3.8-flash` and both `gemma-4` models returned 503; `gemini-2.5-*` returned 404. The user
  chose `gemini-3.6-flash`: a Flash model rather than Flash-Lite, and not a preview. The judge
  cache is keyed by model ID, so every answer is judged again and the judge-human agreement is
  measured anew on the 40 labeled items.
- **Fourth swap (2026-12-09): `nvidia/nemotron-3-ultra-550b-a55b`.** The user moved the judge to NVIDIA's free
  OpenAI-compatible endpoint (`JUDGE_BASE_URL`; only `.env` changes, the code was already
  provider-agnostic) and chose Nemotron 3 Ultra, the largest general model it lists. A test call
  answered with valid JSON. The judge cache is keyed by model ID, so every answer is judged again
  and the agreement is measured anew on the 40 labeled items.

## Alternatives considered
- **Google's native SDK.** Better feature coverage for Gemini, but llama.cpp would need a second
  code path, and the comparison in phase 8 would test two integrations instead of two models.
- **Function calling for structured output.** It works on both servers, but `json_schema` is the
  most direct contract; function calling stays available as a later fallback if needed.
- **LangChain's `with_structured_output` straight in the nodes.** It would tie the graph tests to
  LangChain internals; the protocol keeps the nodes testable with a plain fake.

## Consequences
- Switching to llama.cpp is a config change (`llm.provider: local` and `models.generator`), which
  phase 8 will put in `config/providers/local.yaml`.
- The `json_mode` fallback is sticky per provider instance, so a server that rejects
  `json_schema` costs one failed request per run.
- The Gemini free tier can return 503 ("high demand") or 429 (quota) even after retries; local
  runs then fail with a clear error and must be repeated.
