# Plano — aneel-regulatory-rag (v3, aprovado)

> Cópia versionada do plano aprovado (v3, com todos os ajustes das três rodadas de revisão). O texto do plano abaixo da seção **Status** é o aprovado; mudanças posteriores são registradas em **Status → Decisões tomadas fora do plano**, que prevalecem sobre o texto original.

> **Corte de publicação = Fases 0–5 + README (Fase 7).** A Fase 6 (observabilidade, API e demo) é opcional, e a Fase 8 é bônus.

## Status

_Atualizado em 2026-12-17._

| Fase | Estado | Referência |
|---|---|---|
| 0 — Scaffold | **concluída** (merge em 2026-10-20) | PR #1, commit `4c3bd1b` |
| 1 — Ingestão + parser | **concluída** (merge em 2026-10-22) | PR #3, commit `46ea071` |
| 2 — Chunking + indexação + retrieval | **concluída** (merge em 2026-10-23), incluindo a rodada 5 de revisão | PR #4, commit `6caf7f8`; rodada 5 no PR #6, commit `b4e01de` |
| 3 — Grafo + validação + abstenção | **concluída** (merge em 2026-11-12) | PR #7, commit `377cbfd` |
| 4 — Dataset | **concluída** (merge em 2026-11-12; validação humana concluída em 2026-11-12: 90 de 90 `validated`). Corpus atualizado para a versão de 27/10/2026 (decisões 46 e 47) antes de terminar a validação | PR #8, commit `000e239`; corpus no PR #9, commit `df9cd2c`; validação em `chore/dataset-validated` |
| 5 — Avaliação | **concluída** (confirmada pelo dono em 2026-12-11, depois do merge do PR #17). Código no `main` desde 2026-12-04 (squash dos PRs #11 a #14). Gerador fixado (48), prompt dos IDs (51), reranker com loop e cache (49 e 50), métricas, runner, ablações, cache do juiz, calibração e eval-gate (52 a 57), troca e ritmo do juiz (58 a 60), hybrid determinístico (62), definições (63, 68 e 70), definição de fiel e calibração ampliada (65 e 67), correções e variação do juiz (75 e 76), faithfulness no gate (77) e limiares (78). | PR #11, commit `423341d`; PRs #12 a #14, commit `aa66198`; juiz no PR #16, commit `a5818c1`; correções do juiz e limiares no PR #17, commit `6cedd6f`; relatório de referência do gate `eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md` |
| 7 — README final | **concluída** (merge em 2026-12-17). Com ela, o corte de publicação (Fases 0–5 + 7) está completo. | PR #19, commit `efcf62a` |
| 6 (opcional), 8 (bônus) | pendentes | — |

### Pendências

Lista fixa: atualizada a cada mudança. Todos os itens das Fases 5 e 7 estão fechados.

- [x] **Dono:** validar as 6 perguntas de definições do Art. 2 (`q-091` a `q-096`, lote 4). Feito em 2026-12-01.
- [x] **Dono:** rotular `eval/judge_calibration.jsonl` (18 fiéis, 2 não fiéis). Feito em 2026-12-02.
- [x] **Claude:** rodar `make eval ARGS="--judge"` e commitar o relatório: `eval/reports/2026-12-02_d5cdf70_fd0488cff3b0.md`.
- [x] **Dono:** encerrar ou levar adiante as decisões 27 e 30 (decisão 63). Levadas adiante: um chunk por inciso (decisão 70).
- [x] **Dono:** decidir o que fazer com o juiz, dada a concordância medida (2026-12-02, juiz Gemini, 20 rótulos: acurácia 80,0%, kappa 0,231; 2026-12-09, `nvidia/nemotron-3-ultra-550b-a55b`, 40 rótulos: acurácia 65,0%, kappa 0,376, IC 95% 0,191 a 0,614, `eval/reports/2026-12-09_be54000_1797da173f2e.md`; 2026-12-10, mesmo juiz com as correções da decisão 75, 40 rótulos: acurácia 92,5%, kappa 0,839, IC 95% 0,635 a 1,000, `eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md`). Decisão 64 em reavaliação: ver decisões 65 a 69 e 75. Decidido em 2026-12-11: o faithfulness entra no gate, com folga para a variação do juiz (decisão 77); o answer relevancy fica fora.
- [x] **Claude:** reclassificar c-011 (fiel) e c-015 (não fiel) pela definição da decisão 65. Feito em 2026-12-02, a pedido do dono.
- [x] **Claude:** lote 5 do dataset, com 10 definições do Art. 2 e 4 conceitos ausentes da norma (decisão 68): `q-097` a `q-110`.
- [x] **Dono:** revisar o lote 5, que entrou com `validated`/`bbvmex` pré-preenchidos (decisão 68). Confirmado em 2026-12-10: os 14 itens ficam `validated`; `make validate-dataset` (110 de 110 validados) e `make test` passam.
- [x] **Claude:** ampliar a calibração com 20 itens em draft (`c-021` a `c-040`) e pôr o intervalo do kappa no relatório (decisão 67).
- [x] **Dono:** rotular os itens novos da calibração (decisão 67). Feito em 2026-12-07, com `c-010` mudado para fiel (decisão 71).
- [x] **Claude:** teste do idioma do juiz (decisão 69, B). A instrução em PT-BR não melhorou a concordância; os prompts padrão ficam. Detalhes no PR #12.
- [x] **Claude:** medição do pool das definições e simulação de um chunk por inciso, só CPU (decisão 69, C). A simulação pôs no pool definições que o índice atual não alcança e não mudou o recall das perguntas fora do Art. 2. Detalhes no PR #12; números só entram em docs depois de um relatório.
- [x] **Dono:** decidir se implementa um chunk por inciso no Art. 2 (decisões 27 e 30). Aprovado em 2026-12-03; implementado e medido na `feat/art2-per-inciso` (decisão 70).
- [x] **Claude:** gerar as respostas do lote 5 (`q-097` a `q-110`): `eval/reports/2026-12-03_4e296f2_1797da173f2e.md`.
- [x] **Claude:** rodar o juiz sobre esse relatório (`make eval ARGS="--judge"`; respostas em cache). Feito em 2026-12-09: `eval/reports/2026-12-09_be54000_1797da173f2e.md`. O `gemini-3.1-flash-lite` ficou em 503 de 03/12 a 08/12; depois o juiz foi o `gemini-3.6-flash` (decisão 72) e agora é o `nvidia/nemotron-3-ultra-550b-a55b` (decisão 73).
- [x] **Claude:** repetir as ablações de retrieval na `fix/hybrid-tiebreak` (decisão 69, D): `eval/reports/2026-12-02_af1304b_fd0488cff3b0_partial.md`. O top 5 da configuração principal não mudou nas 76 perguntas antigas.
- [x] **Claude:** correção do contexto do juiz (decisão 66) e prompt de divisão em afirmações que mantém a condição e o contexto da pergunta (decisão 74, opção b), numa só reavaliação de todas as respostas (cerca de 3 h no endpoint da NVIDIA, sem GPU local). Feito em 2026-12-10 na `fix/judge-context-claims` (decisão 75): `eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md`.
- [x] **Claude:** depois dessa reavaliação, repetir a medição da concordância para medir a variação do juiz (3 dos 14 alarmes falsos mudaram de veredito numa segunda chamada; decisão 74). Feito em 2026-12-10 com `make judge-variance` (decisão 76): `eval/reports/2026-12-10_9b94254_1797da173f2e_judge-variance.md`.
- [x] **Dono:** definir `eval/thresholds.yaml` a partir do relatório `eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md`; aí `make eval-gate` passa a valer. Aprovados em 2026-12-11 (decisão 78); `make eval-gate` passa nesse relatório.
- [x] **Dono:** revisar e fazer o merge dos PRs #11 a #14. Feito em 2026-12-04 (squash).
- [x] **Dono:** merge do PR #15 (status do PLAN e rótulos `c-021` a `c-040`). Feito em 2026-12-10.
- [x] **Dono:** merge do PR #16 (juiz `nvidia/nemotron-3-ultra-550b-a55b`, relatório de 2026-12-09, decisões 73 e 74). Feito em 2026-12-10.
- [x] **Dono:** merge do PR #17 (correções e variação do juiz, lote 5 confirmado, limiares; decisões 75 a 78). Feito em 2026-12-11 (squash).
- [x] **Claude:** marcar a Fase 5 como concluída nesta seção quando os itens acima fecharem e o dono confirmar. Feito em 2026-12-11.
- [x] **Dono:** merge do PR #19 (Fase 7, README final). Feito em 2026-12-17.
- [ ] **Dono:** decidir o escopo da Fase 8: o gerador já é local desde a Fase 5 (decisão 48), e comparar com um gerador hospedado esbarra na cota do free tier.
- A Fase 6 só começa com autorização do dono.

### Decisões tomadas fora do plano

| # | Decisão | Onde está registrada |
|---|---|---|
| 1 | **A âncora `#articleN` não funciona** no leis.org ao vivo: o span só tem `data-summary-id` e o sumário rola via JS. Em lugar dela, `source_url` é um **text fragment** (`#:~:text=<prefixo>`), descrito abaixo. Isto substitui o "`source_url` se a âncora funcionar" da Fase 1 e a linha de risco correspondente. | ADR-002 |
| 2 | Regras do `source_url`: o prefixo tem 6 palavras (`corpus.fragment_min_words`) e não inclui o rótulo do dispositivo. Ele cresce até ser único no texto inteiro da página, **incluindo o texto riscado**. Os caracteres `-`, `,` e `&` vão escapados. Unit revogado e unit sem prefixo único recebem `None`. A função pura (`ingest/source_url.py`, 18 testes) foi implementada já na Fase 0; a ligação com os units fica para a Fase 1. | ADR-002, PR #1 |
| 3 | **Links abertos a frio não destacam o trecho:** o desafio do Cloudflare descarta o fragmento e a página abre no topo. O destaque só funciona em Chromium com a página já aberta. Por isso, a citação sempre mostra o ID do dispositivo e a quote, e o link é só uma conveniência. | ADR-002, README |
| 4 | O Qdrant está fixado em `v1.19.1`, para casar com o `qdrant-client` 1.19.1. | `docker-compose.yml` |
| 5 | O `make help` usa `scripts/make_help.py` em vez de grep/awk, para funcionar no PowerShell e no Git Bash. | `Makefile` |
| 6 | Os smoke tests de modelos rodam com `make smoke` (marker `smoke`, excluído por `addopts`) e precisam do `.env` preenchido. | `pyproject.toml`, PR #1 |
| 7 | **O runner do CI está fixado em `ubuntu-24.04`** por reprodutibilidade. As actions usam a última versão major em Node 24: `actions/checkout@v7`, `astral-sh/setup-uv@v10.3.0` e `gitleaks/gitleaks-action@v3`. O ADR-005 foi criado antes da Fase 5 para registrar isso; a parte de avaliação fica para a Fase 5. | ADR-005 |
| 8 | O único artifact do CI é o `gitleaks-results.sarif`, com os segredos ocultados (`--redact`). Ele não contém o `.env` nem nada de `data/raw/`. | ADR-005, PR #1 |
| 9 | A seção "Status" deste documento e o `CLAUDE.md` na raiz registram as regras permanentes do projeto. | PR #2 |
| 10 | **Correções da inspeção da Fase 1** aos números da seção "O que a inspeção do HTML mostrou":<br>• os IDs têm ponto (`article23.`);<br>• há 156 "Redação dada" + 204 "Redação acrescida" (o "339" contava `<b>` com anotação);<br>• há 16 `<img>` no texto (e não 28);<br>• não existe Subseção;<br>• o Art. 35 vigente não tem `span.artigo`. | ADR-002 |
| 11 | **O `<br>` simples também separa dispositivos.**<br>• Um unit começa numa linha com rótulo aceito pela sequência do pai (os rótulos riscados contam).<br>• Linhas sem rótulo são continuação.<br>• Rótulos fora de sequência viram continuação e vão para o relatório (o único caso é "C - é o consumo", no Art. 73-A). | ADR-002 |
| 12 | **Vigência:**<br>• todo texto riscado é descartado, exceto quando há "(Revogado…)" logo depois, caso em que o bloco riscado contíguo fica `revoked`;<br>• o status vem da anotação ("dada" → `amended`, "acrescida" → `added`);<br>• uma linha em negrito sem anotação herda a próxima anotação do bloco;<br>• a regra "`<b>` sem anotação = added" do plano não tem casos reais. | ADR-002 |
| 13 | **Citações de outras normas** (Arts. 672–676) ficam em modo citação até "(NR)" e geram `quotes_other_norm: true`, sem perder a indexação. O fallback `^Art. N` só vale fora de citação e para o sucessor do artigo anterior. | ADR-002 |
| 14 | **Defeitos do texto oficial tratados e reportados:**<br>• rótulo dobrado (Art. 250);<br>• `<br>` perdido antes do § 2º (Art. 666);<br>• • alínea repetida e alínea ausente (Art. 668, III).<br>O Art. 485 **não** é defeito: os §§ 5º e 6º estão na mesma linha do § 4º, sem `<br>`. Numa lacuna de sequência, o parser procura o rótulo faltante dentro do unit anterior (seguido de palavra maiúscula) e divide ali; cada divisão vai para a seção "Inline label repairs" do relatório. No corpus inteiro, só o Art. 485 é reparado assim. | `ingest_report.md`, ADR-002 |
| 15 | **Anexos:**<br>• o I vai por cláusula, os II e III com um unit cada, e o IV com um unit por linha da tabela;<br>• os anexos não entram no dataset do MVP;<br>• o `amended_by` registra só a versão vigente. | ADR-002 |
| 16 | **O texto é salvo em NFC.** NFKC e casefold só valem na comparação de citações (Fase 3). | ADR-002 |
| 17 | **Módulos além da lista do plano:**<br>• `ingest/labels.py` (rótulos, compartilhado com `source_url.py`) e `ingest/pipeline.py`;<br>• `scripts/cut_fixtures.py`, que recorta as fixtures reais do recorte;<br>• os alvos `make extract` e `make fixtures`. | PR #3 |
| 18 | **Chunking estrutural pela árvore de dispositivos**, e não só por §: o Art. 2 tem 66 incisos e nenhum §. Quando um ramo não cabe em `chunking.max_chars` (3000 caracteres), a cabeça (caput, §, inciso) vira contexto dos filhos, e os pedaços consecutivos são agrupados enquanto couberem. Todo chunk repete o caminho e o caput. Um dispositivo nunca é dividido; só um chunk de um único dispositivo pode passar do limite (hoje, uma cláusula do Anexo I). Tamanhos em caracteres, não em tokens. | ADR-002 |
| 19 | **`unit_ids` lista só o corpo do chunk**, sem o contexto repetido; cada unit está em exatamente um chunk. Dispositivos revogados ficam em chunks próprios (`…:revN`, `status: revoked`), com o caput vigente como contexto. O `status` do chunk é só `active` ou `revoked`; `amended`/`added` ficam nos units. O chunk ganhou `article_ids` (todos os artigos cobertos), porque a janela fixa pode cruzar artigos. | ADR-002 |
| 20 | **Config do retrieval:** `k_rerank` virou `k_candidates` (20, entrada do reranker) e `k_final` (5, devolvido por todos os modos, para comparar modos com o mesmo k). Nova seção `embedding` (`batch_size`, `max_length` e `rerank_max_length` = 2048 tokens; o padrão de 512 do reranker truncaria chunks). Novos `chunking.max_chars`, `fixed_size` (1000) e `fixed_overlap` (200). | `config/default.yaml`, ADR-003 |
| 21 | **Uma coleção por estratégia de chunking:** `<qdrant.collection>_<strategy>` (ex.: `ren1000_v1_structural`), para a ablação não sobrescrever o índice padrão. IDs de ponto são UUIDv5 do `chunk_id`. O cache de embeddings é um SQLite em `data/cache/`. | ADR-003 |
| 22 | **Sem IDF no vetor esparso:** os pesos léxicos do bge-m3 já são aprendidos. Embedder e reranker falsos (`HashEmbedder`, `OverlapReranker`) ficam no pacote, para o CI rodar os 4 modos sem modelos. Eles não são selecionáveis por config: só os testes os instanciam. | ADR-003 |
| 23 | **Proveniência do índice** (review do PR #4, item 2): o `make index` grava nos metadados da coleção Qdrant o `corpus_sha256` (do recorte), o `parser_version` e um `index_config_hash`. Antes, ele confere se o `data/processed` veio do recorte e do parser atuais. O `Retriever` (com `expected`) e o CLI de query falham logo (`IndexMismatchError`) se algum dos três divergir, ou se a coleção não existir ou não tiver metadados. O `index_config_hash` cobre só o que muda os vetores e o payload (coleção, `chunking`, modelo de embedding e `embedding.max_length`), e não o `config_hash` completo: modo e k são escolhas de consulta, e as ablações de retrieval da Fase 5 reaproveitam o mesmo índice. | ADR-003, `retrieval/provenance.py` |
| 24 | **`context_unit_ids`** (review do PR #4, item 5): cada chunk lista os units repetidos como contexto (caput, § ou inciso pai), separados de `unit_ids`, que segue só com o corpo (base das métricas de recall). **Para a Fase 3:** a validação de citação aceita um unit presente em `unit_ids` **ou** em `context_unit_ids` dos chunks recuperados. | ADR-002, Fase 3 |
| 25 | **Para a Fase 5** (review do PR #4, item 6): o relatório inclui o recall@`k_candidates` (20) do modo `hybrid`, que é o teto do reranker: ele só reordena esse conjunto, então nenhum recall@5 do `hybrid+rerank` pode passar dele. | Fase 5 |
| 26 | **Latência do `hybrid+rerank` em CPU** (review do PR #4, rodadas 3 e 5): alta demais para uso interativo, e quase todo o tempo é do reranker. A medição avulsa, com setup e números, está no [comentário do PR #4](https://github.com/Bbvmex/aneel-regulatory-rag/pull/4#issuecomment-6346818825). Pela regra do `CLAUDE.md`, nenhum número de desempenho entra nos docs sem um relatório em `eval/reports/`. **No início da Fase 5, antes de qualquer mudança que afete resultado:**<br>a. diagnosticar o reranker: tokens reais por par, padding até `max_length` ou até o par mais longo do lote, threads do torch e tamanho do lote;<br>b. cachear os scores do reranker pela chave (pergunta, hash do chunk, `reranker_model`, `rerank_max_length`);<br>c. incluir na ablação `rerank_max_length` 512/1024 e `k_candidates` 10/20, e escolher o padrão pelos números e pelo teto de recall@20 (decisão 25). | PR #4, Fase 5 |
| 27 | **Item de atenção para a Fase 5** (review do PR #4, rodada 3): os chunks do Art. 2 juntam cerca de 10 definições cada. Se o recall nas perguntas sobre definições for baixo, considerar um chunk por definição, **só no Art. 2**. → **Opção (b) aprovada em 2026-12-01: medir antes (decisão 63).** | Fase 5 |
| 28 | **Modelos fixados por commit e carregados offline** (review do PR #4, rodada 5, itens 2 e 3):<br>• `models.embedding_revision` e `models.reranker_revision` guardam o commit do Hub (40 caracteres hex; o `settings.py` rejeita branch, tag ou hash curto);<br>• a revisão do embedding entra no `index_config_hash` e no id do cache de embeddings. A do reranker não entra no índice, porque ele só reordena na consulta (mesmo critério de modo e k), mas entra no `config_hash` completo dos relatórios;<br>• os modelos são carregados só do cache local (`local_files_only`), e um cache ausente gera um erro claro ("run `make models`"). `make models` baixa as revisões fixadas uma vez, sem ONNX e sem imagens;<br>• `make index`, `make query` e `make eval` exportam `HF_HUB_OFFLINE=1`, o que evita o HTTP 429 do Hub visto na revisão manual. | ADR-003, `retrieval/hub.py` |
| 29 | **Atenção na Fase 5, paráfrases** (rodada 5, item 4): em "cortou minha luz sem avisar", o `sparse` não trouxe artigo de suspensão, o `hybrid` empatou ruído do sparse com o artigo certo no topo, o `dense` acertou e o rerank tirou o ruído. A ablação deve reportar `dense` × `hybrid` num recorte de paráfrases. Detalhes no [comentário da rodada 5](https://github.com/Bbvmex/aneel-regulatory-rag/pull/4#issuecomment-6370315213). | Fase 5 |
| 30 | **Atenção na Fase 5, definições** (rodada 5, item 5): em "O que são bandeiras tarifárias?" (resposta no `art-2-inc-II`), o Art. 2 ficou fora do top 5 no `dense` e no `hybrid`, dominado pelos Arts. 307–310, e só entrou com o rerank. Isso confirma a decisão 27, e mostra que a definição estava no pool de candidatos do `hybrid` (teto da decisão 25). → **Ver decisão 63.** | Fase 5 |
| 31 | **Para a Fase 3** (rodada 5, item 6): os scores do reranker saturam perto do máximo em algumas consultas. **Nunca usar o score do reranker como limiar de abstenção**; quem decide é o `grade_context`. | Fase 3 |
| 32 | **Para a Fase 5** (rodada 5, item 7): a avaliação carrega os modelos uma vez por execução, e não uma vez por pergunta. | Fase 5 |
| 33 | **Candidatas para a Fase 4** (rodada 5, item 8), que entram como `draft`, como todas: "O que é unidade consumidora?" (não há definição explícita, então é um quase-acerto sem resposta) e "prazo do orçamento" (Arts. 56 e 64, `multi_article`). | Fase 4 |
| 34 | **O `Retriever` ganhou `candidates()` e `rerank()`**, e o `search()` virou a composição dos dois, com o mesmo comportamento. Assim, os nós `retrieve` (pool de `k_candidates`) e `rerank` (corte em `k_final`) do grafo reaproveitam o código da Fase 2. `check_processed()` saiu do `index.main` para o grafo também conferir o `units.jsonl`. | ADR-004, PR #7 |
| 35 | **Novas seções de config:**<br>• `llm` (`provider: gemini \| local`, `structured_output`, `max_parse_retries`, `max_retries`, `timeout_s`);<br>• `abstention` (`message`, `n_snippets: 3`);<br>• `prompts` (caminhos dos templates).<br>O `config_hash` passou a incluir o hash do conteúdo de cada prompt e o SHA-256 do corpus, como o plano previa. | `config/default.yaml`, ADR-004, ADR-006 |
| 36 | **Detalhes da política D6:**<br>• a regra "resposta não abstida sem citação é inválida" fica no validador, e não no schema Pydantic, para passar pelo retry de citação com erro explícito (e não pelo retry de parse);<br>• uma única citação `invalid` reprova a resposta inteira; `imprecise` passa;<br>• `imprecise` vale para qualquer ancestral (artigo citado com quote de §, ou § com quote de alínea);<br>• aspas simples e duplas tipográficas viram `"`; reticências só são removidas nas pontas da quote;<br>• o erro de citação indica o unit do contexto que contém a quote, para o retry corrigir o ID. | ADR-004 |
| 37 | **Abstenção:** quatro motivos (`no_results`, `insufficient_context`, `model_abstained`, `citations`). Retrieval vazio abstém sem chamar o LLM. Abstenção do próprio modelo não gera retry. **Erro de API (503, 429, timeout) não vira abstenção**: o CLI reporta o erro, porque abster significa que a norma não responde. | ADR-004, ADR-006 |
| 38 | O `llm.provider` troca só o endpoint do **generator**. O juiz usa sempre `JUDGE_*`, para a comparação da Fase 8 não mudar o juiz. | ADR-006 |
| 39 | **Prompts em inglês**, com a instrução de responder em PT-BR, seguindo a regra de código e docs em inglês. O placeholder dos templates é `{nome}` com substituição simples (sem `str.format`), porque o texto da norma tem chaves e "R$". | `prompts/`, `graph/nodes.py` |
| 40 | Novo alvo `make ask Q="…"` (`python -m aneel_rag.graph`). `make smoke` passou a exportar `HF_HUB_OFFLINE=1`, já que o smoke do grafo carrega os modelos. | `Makefile` |
| 41 | **Timeout das chamadas ao LLM em 300 s** (`llm.timeout_s`). O endpoint do Gemini levou cerca de 240 s numa pergunta real, e cada retry por timeout gasta a cota diária. | `config/default.yaml`, PR #7 |
| 42 | **As perguntas candidatas da Fase 4 são escritas pelo Claude Code**, e não pelo Gemini: a cota gratuita (20 requisições/dia) não comporta a geração, e o gerador avaliado não deve escrever a própria prova. A amostragem continua determinística (seed 1000, estratificada por Título, alternando capítulos, um artigo por candidata, sem repetição entre lotes), e o `draft_questions add` só grava `draft`. O `prompts/draft_questions.md` guarda as regras de autoria. | ADR-007 |
| 43 | **Cotas por lote:** 30 por lote, com as sobras rodando entre categorias (10/6/7/7, 10/7/6/7, 10/7/7/6). Novo status `rejected` (com `validated_by`) para descartar sem apagar. A regra "sem IDs `annex-*`" vale para todas as categorias, já que os anexos estão fora do dataset (decisão 15). O CI confere o `dataset.jsonl` contra o corpus parseado do recorte. | ADR-007, `eval/schema.py` |
| 44 | **Correção da decisão 33:** "unidade consumidora" **tem** definição explícita (`art-2-inc-L`), então "O que é unidade consumidora?" não é um quase-acerto sem resposta e ficou fora das `unanswerable`. Também têm resposta o tempo de espera no atendimento presencial (Art. 380, 30 min) e a potência máxima de um MIGDI (Art. 523, 100 kW). A candidata "prazo do orçamento" (Arts. 56 e 64) não entrou nos lotes sorteados. | ADR-007 |
| 45 | **Avaliação sem cota do Gemini:** o RAGAS (faithfulness, answer relevancy) e a concordância juiz × humano ficam **TBD** até haver cota para o juiz. O modelo gerador da Fase 5 é **definido no início da fase**, provavelmente local via llama.cpp (`llm.provider: local`), com GGUF fixado por SHA-256. **Hardware:** i7-10870H, 64 GB de RAM, RTX 2070 Super com 8 GB; é um notebook que esquenta, então a GPU não pode ficar em 100% por muito tempo (offload parcial, lotes com pausa, cache para retomar). | ADR-005 |
| 46 | **Corpus atualizado para a versão de 27/10/2026** (REN nº 1.174/2026, reforma da migração para o ACL; snapshot de 2026-11-12). O SHA do recorte passou a `4c0dbc7f…`, e todo índice e relatório anterior fica inválido pela proveniência. **Parser 1.1.0:** ao subir pelo bloco riscado antes de "(Revogado …)", o parser para quando o rótulo se repete, porque a cópia de cima é redação superada (caso do Art. 169, revogado logo após a redação de 2023). Teste de regressão: o parser novo sobre o recorte antigo produz os mesmos 4.198 units. Fixtures recortadas da versão nova: o `g4` passou ao Art. 655-D (o § 5º do Art. 160 foi revogado), e entraram o `c_struck_labels` (Art. 160) e o `h6_revoked_after_superseded` (Art. 169). O sufixo dos arquivos de figura muda a cada captura e deixou de entrar nos testes. | ADR-002, `ingest_report.md` |
| 47 | **Impacto no dataset:** a q-039 (o Art. 169 foi revogado) e a q-074 (o prazo do Art. 96-A passou para o Art. 166-A) foram reescritas e continuam `draft`. As 38 validações (q-001 a q-038, feitas sobre o snapshot de 02/06/2026) continuam válidas: nenhum unit esperado mudou de texto, fora o nome de figura. A q-029 (`unanswerable`) teve o unit de origem alterado, mas a norma continua sem preços do ACL. | `eval/dataset.jsonl` |
| 48 | **Gerador da Fase 5: Qwen3.6-35B-A3B local** (llama.cpp build `b12110`, GGUF `unsloth/Qwen3.6-35B-A3B-GGUF` UD-Q4_K_M, SHA-256 fixado), escolhido por piloto entre Qwen3.6-35B-A3B, Qwen3.5-9B, Gemma 4 26B-A4B e Gemma 4 12B, com 12 perguntas validadas (3 por categoria). O Gemma 4 26B-A4B fica de reserva. Nova seção `local_llm` no config (arquivo, SHA-256, quantização, build e parâmetros do servidor) e `make llm-server`, que confere o hash e o build antes de subir. `llm.provider` passou a `local`; os caminhos da máquina (`GGUF_DIR`, `LLAMA_SERVER_BIN`) ficam no `.env`. O piloto é `make generator-pilot`. | ADR-008, `eval/reports/2026-11-12_c2b8452_487b79b3beea_generator-pilot.md` |
| 49 | **Reranker com loop próprio** (decisão 26, itens a e b): o `FlagReranker.compute_score` roda o primeiro lote, o dos pares mais longos, duas vezes para testar o tamanho do lote. O `BGEReranker` agora carrega o modelo pelo FlagEmbedding, mas pontua com loop próprio (pares ordenados por tamanho, padding por lote, `inference_mode`), com os mesmos scores. Novo `embedding.rerank_batch_size: 1`, separado do lote de embeddings: sem padding, foi o mais rápido nesta CPU. Diagnóstico em `scripts/diagnose_reranker.py`; as medições estão no PR. Nenhum par (pergunta, chunk) passou de 1024 tokens, então `rerank_max_length` 1024 e 2048 são equivalentes no corpus atual; a ablação 512/1024 e `k_candidates` 10/20 (item c) fica para o runner de avaliação. | ADR-003 |
| 50 | **Cache dos scores do reranker** em `data/cache/rerank.sqlite`, com chave SHA-256 de (reranker, revisão, `rerank_max_length`, pergunta, texto do chunk). `make ask`, `make query` e a avaliação usam o mesmo cache. | ADR-003 |
| 51 | **IDs sem colchetes no prompt:** o `generate.md` dizia "copied exactly from the brackets", e o Qwen3.5-9B e o Gemma 4 12B escreviam `[art-…]`, o que invalidava todas as citações e levava à abstenção em respostas certas. O prompt e a descrição de `Citation.unit_id` no schema agora pedem o ID sem colchetes, com exemplo. No relatório do piloto, nenhum candidato usou colchetes. | `prompts/generate.md`, ADR-008 |
| 52 | **Ablações como overlays:** `config/ablations/*.yaml` sobrescrevem só as chaves que definem (`load_config(overlays=...)`), e `config/eval.yaml` guarda a lista, os k do recall, as pausas da GPU, o juiz e a amostra de calibração. Além das quatro do plano, entraram `rerank_512` e `k_candidates_10` (decisão 26c); 1024 não roda, porque equivale a 2048 (decisão 49). A coleção fixed sai de `make index OVERLAY=config/ablations/fixed_chunking.yaml`. | ADR-005 |
| 53 | **Definições das métricas:** recall e MRR por artigo usam os `article_ids` do chunk; por unit, só `unit_ids` (corpo). Variantes com reranker reportam o recall do pool em `k_candidates` (teto da decisão 25). As taxas de citação usam a última tentativa de cada pergunta, para contar as citações inválidas de respostas rejeitadas. Métrica extra: respostas que citam um unit esperado (ou ancestral ou descendente). As janelas fixas listam todo unit e artigo que tocam, o que favorece a variante fixed no nível de artigo; o relatório avisa. | ADR-005, `eval/metrics.py` |
| 54 | **Recortes:** nenhum item validado espera unit do Art. 2, então o recorte de definições ficou vazio e as decisões 27 e 30 seguem abertas. O dataset não marca paráfrases, então a decisão 29 é lida pelas linhas por categoria. | relatório da Fase 5 |
| 55 | **Grafo completo retomável:** o runner sobe o próprio `llama-server` pela checagem de pins (ADR-008) e recusa rodar se já houver um no ar. Cada resposta vai para `data/cache/eval/<config hash>/` com o SHA do git que a produziu; uma execução interrompida retoma, e perguntas com erro rodam de novo. Pausa e espera de temperatura da GPU entre perguntas. | ADR-005, `eval/run_eval.py` |
| 56 | **RAGAS 0.4** (`metrics.collections`), juiz pelo endpoint `JUDGE_*` e embeddings bge-m3 locais, só com `--judge`. O ragas 0.4.3 importa um módulo removido no `langchain-community` 0.4.2, então o grupo `eval` fixa `langchain-community>=0.4,<0.4.2`. A calibração considera "fiel" um score de faithfulness ≥ `judge.faithful_threshold` (1.0, mesma definição do rótulo humano). | ADR-005, `pyproject.toml` |
| 57 | **Relatórios e gate:** `eval/reports/<data>_<sha>_<config hash>.{md,json}` (`_partial` se uma parte for pulada), gravados com LF. O JSON tem `gate_metrics` com nomes planos; `eval/thresholds.yaml` mapeia nomes para `min`/`max`. O gate lê o relatório completo mais novo do config hash atual e falha com limiares vazios, métrica TBD ou limiar não atingido. Os helpers comuns (GPU, saúde do servidor, estado do git) foram para `eval/runtime.py`. | ADR-005, `eval/gate.py` |
| 58 | **Troca do juiz (2026-11-30):** `gemini-3.1-pro-preview` → `gemini-3.8-flash` (GA, ID fixo). No free tier o Pro preview tem cota `limit: 0` (HTTP 429), então nunca rodaria. Os codinomes `gemini-4-*` foram descartados por não terem descrição nem versão datada. O `config_hash` deixou de cobrir `models.judge`: o juiz não muda retrieval nem respostas, o cache dele já é chaveado pelo ID e todo relatório grava o ID. Assim a troca não invalida as 90 respostas em cache. | ADR-006, `config/default.yaml` |
| 59 | **Segunda troca do juiz (2026-12-01):** `gemini-3.8-flash` → `gemini-3.1-flash-lite` (GA, ID fixo). No free tier, prompts do tamanho do juiz (~11 mil caracteres) recebiam HTTP 503 em todas as tentativas no 3.8 e no 3.5 Flash; o Flash-Lite respondeu. É o juiz mais fraco dos três, e a calibração juiz × humano diz se dá para confiar nele. Pagar por um juiz mais forte está descartado (decisão 61). | ADR-006, `config/default.yaml` |
| 60 | **Ritmo do juiz no free tier:** pausa de `judge.pause_s` (25 s) depois de cada julgamento novo (cerca de 5 requisições; o limite é 15/min) e, em HTTP 429 ou 503, espera `rate_limit_wait_s` (60 s) e tenta de novo até `rate_limit_retries` (5) vezes. Valores em `config/eval.yaml`. | ADR-005, `eval/ragas_metrics.py` |
| 61 | **Gasto zero (permanente, 2026-12-01):** o projeto não paga por nada: nem faturamento de API, nem planos, hospedagem ou ferramentas pagas. Só free tiers e recursos locais. Quando um free tier não basta, adapta-se (modelo menor, ritmo, cache, espera) em vez de pagar. | `CLAUDE.md` |
| 62 | **Hybrid determinístico (PR `fix/hybrid-tiebreak`):** o RRF do Qdrant empata com frequência e não tem ordem estável nos empates, então a ablação `hybrid` mudava entre execuções. Agora todos os candidatos fundidos são buscados e ordenados por score e depois por chunk ID antes do corte. O `dense` e todas as variantes com reranker não mudaram; os números novos do `hybrid` estão em `eval/reports/2026-12-01_caedc18_fd0488cff3b0.md`. | ADR-003, `retrieval/modes.py` |
| 63 | **Decisões 27 e 30, opção (b): medir antes de mudar o chunking** (aprovada em 2026-12-01). Um lote suplementar (lote 4, `SUPPLEMENTS` em `eval/schema.py`) traz 6 perguntas `factual_single` sobre definições do Art. 2, sorteadas com seed entre os incisos do Art. 2 e escritas como draft (ADR-007). Depois da validação, o recorte `definitions_art2` do relatório diz se o recall basta; só um recall baixo levaria a um chunk por definição. | ADR-007, `eval/schema.py`, `eval/dataset.jsonl` (lote 4) |
| 64 | **Juiz só indicativo** (aprovada em 2026-12-02). Com 20 rótulos do dono, o juiz `gemini-3.1-flash-lite` concorda em 80,0% (kappa 0,231; `eval/reports/2026-12-02_d5cdf70_fd0488cff3b0.md`). A investigação (3 repetições por item, resultados idênticos) mostra erro sistemático, não ruído: o RAGAS quebra a resposta em afirmações soltas e o juiz perde as condições (c-012, c-015: frases condicionais viram afirmações absolutas e são reprovadas), exige o nome da norma que os trechos não trazem (c-004) e não vê extrapolação que depende da pergunta (c-011: a regra geral aplicada à autoleitura passa). Faithfulness e answer relevancy continuam no relatório como sinal indicativo e ficam **fora** de `eval/thresholds.yaml`. → **Em reavaliação (2026-12-02):** a investigação refeita mostrou que o c-011 é diferença de definição, não erro do juiz, e que o c-015 tem uma afirmação de fato sem suporte; com 2 negativos em 20 o kappa não sustenta conclusão. Ver decisões 65 a 69. | ADR-005 |
| 65 | **Definição de fiel** (dono, 2026-12-02): uma resposta é fiel quando toda afirmação dela está presente no texto dos trechos. Se a regra se aplica ao caso da pergunta não faz parte da fidelidade; isso é medido pela citação da unidade esperada. Pela nova definição, c-011 passa a fiel (as afirmações são o Art. 324, § 2º) e c-015 passa a não fiel ("Não é obrigatório" sem a condição da sede municipal não está no texto); c-010 continua não fiel. Reclassificação feita pelo Claude a pedido do dono. | `eval/VALIDATION_GUIDE.md`, `eval/judge_calibration.jsonl` |
| 66 | **Correção planejada do contexto do juiz** (2026-12-02): o juiz recebe `chunk.text`, sem o nome da norma, sem os IDs e sem a marca de revogado, e o gerador recebe tudo isso (`format_context`). No c-004 a única afirmação foi reprovada só por citar a REN 1.000/2021. A correção passa ao juiz o mesmo contexto do gerador; muda a chave do cache e exige reavaliar todas as respostas, por isso fica planejada até o dono autorizar. | `eval/run_eval.py`, `eval/ragas_metrics.py` |
| 67 | **Mais negativos na calibração** (dono, 2026-12-02): cerca de 10 respostas reais com chance de serem não fiéis (juiz abaixo de 1,0 ou sem citar a unidade esperada) e cerca de 10 perturbações controladas de respostas corretas (prazo ou valor trocado, condição removida, entidade trocada). Entram em draft; o dono rotula. O relatório passa a trazer o intervalo de bootstrap do kappa e a taxa de detecção de não fiéis. | `eval/judge_calibration.jsonl`, `eval/metrics.py` |
| 68 | **Lote 5, definições** (dono, 2026-12-02): 10 perguntas `factual_single` sobre incisos do Art. 2 ainda não usados (sorteio com seed, como no lote 4) e 4 `unanswerable` que perguntam explicitamente o conceito de um termo que a norma não define. Novo recorte `definitions_unanswerable`. **Exceção autorizada pelo dono à regra de draft:** os itens entram com `validated`/`bbvmex` pré-preenchidos e o dono os revisa depois; o campo `notes` registra isso. | ADR-007, `eval/schema.py`, `eval/dataset.jsonl` (lote 5) |
| 69 | **Testes planejados** (dono, 2026-12-02): (B) idioma do juiz, prompts padrão do RAGAS contra prompts com instrução em PT-BR, nos itens de calibração e com cache separado; (C) posição da definição certa no pool de 20 candidatos por modo e simulação de um chunk por inciso do Art. 2 em coleção temporária do Qdrant, só CPU; (D) ablações de retrieval repetidas na `fix/hybrid-tiebreak` (hybrid determinístico). | PR #12, PR #13 |
| 70 | **Um chunk por inciso no Art. 2** (dono, 2026-12-03; fecha as decisões 27 e 30): no chunking estrutural, os artigos listados em `chunking.per_inciso_articles` (só `art-2`) viram um chunk por inciso do caput, com suas alíneas e o caput como contexto, sem o limite de `max_chars`. Relatório `eval/reports/2026-12-03_4e296f2_1797da173f2e.md` (110 itens, sem juiz) contra `2026-12-02_af1304b_fd0488cff3b0_partial.md` (mesmos 86 itens respondíveis, chunks antigos): recall@5 de artigo da configuração principal de 90,9% para 94,4%; recorte `definitions_art2` de 75,0% para 93,8% (n=16); pool de artigo de 93,0% para 96,5%. No pipeline, das 16 definições só q-105 (fora do top 5) e q-099 (trecho certo recuperado, citação inválida duas vezes) se abstiveram; os 4 conceitos ausentes da norma foram recusados. O juiz não rodou: o `gemini-3.1-flash-lite` respondeu 503 (alta demanda) em duas tentativas. | `config/default.yaml`, `src/aneel_rag/chunking/structural.py`, PR #14 |
| 71 | **Rótulos da calibração ampliada** (dono, 2026-12-07): `c-021` a `c-040` rotulados e `validated`, com 40 itens validados no total. O dono também mudou o rótulo de `c-010` (`q-040`) de não fiel para fiel. A concordância do relatório de 2026-12-02 usou o rótulo antigo e não é comparável à próxima medição. |
| 72 | **Terceira troca do juiz** (dono, 2026-12-08): `gemini-3.1-flash-lite` → `gemini-3.6-flash` (ID fixo). O Flash-Lite deu HTTP 503 em todas as chamadas de 03/12 a 08/12. Numa sondagem com um prompt do tamanho do juiz, responderam `gemini-3.6-flash`, `gemini-3.5-flash`, `gemini-3.5-flash-lite` e `gemini-3-flash-preview`; os demais deram 503 ou 404. O cache do juiz é chaveado pelo ID, então todas as respostas são julgadas de novo e a concordância é medida de novo nos 40 itens. | ADR-006, `config/default.yaml` |
| 73 | **Quarta troca do juiz** (dono, 2026-12-09): `gemini-3.6-flash` → `nvidia/nemotron-3-ultra-550b-a55b` (ID fixo), pelo endpoint OpenAI-compatível gratuito da NVIDIA (`JUDGE_BASE_URL` no `.env`; o código não muda). Uma chamada de teste devolveu JSON válido. O cache do juiz é chaveado pelo ID, então todas as respostas são julgadas de novo e a concordância é medida de novo nos 40 itens. | ADR-006, `config/default.yaml` |
| 74 | **Revisão dos alarmes falsos do juiz** (dono, 2026-12-10): dos 14 itens rotulados fiéis e julgados não fiéis pelo `nvidia/nemotron-3-ultra-550b-a55b`, 3 (c-003, c-007, c-030) passam a 1,0 numa segunda chamada; 10 vêm da divisão em afirmações, que perde a condição ou o contexto da pergunta (c-006, c-012, c-018, c-020 a c-024, c-026, c-029); 1 exige o nome da norma (c-004, decisão 66). Os rótulos de c-004 e c-026 foram revistos e **mantidos** como fiéis. Análise exploratória no PR #16, sem relatório. | `eval/judge_calibration.jsonl` |
| 75 | **Correções do juiz aplicadas** (dono, 2026-12-10, opção A): (1) o juiz recebe a mesma seção de trechos do gerador (`context_section`: nome da norma, IDs, marca de revogado), também nos itens de calibração, que guardam só o texto dos chunks e são remapeados para o chunk atual (o c-021 é anterior a uma correção do corpus e vai para o chunk quase idêntico); (2) o faithfulness divide a resposta com `prompts/judge_statements.md` (condições e contexto da pergunta mantidos), configurado em `judge.statement_prompt`. A chave do cache passa a ser o ID do modelo mais o hash desse prompt, então todas as respostas são julgadas de novo. Relatório: `eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md`; dos 14 alarmes falsos, 12 deixaram de ser (c-029 e c-030 continuam) e c-011 passou a alarme falso. | ADR-005, `eval/ragas_metrics.py`, `eval/run_eval.py` |
| 76 | **Variação do juiz medida** (dono, 2026-12-10): `make judge-variance` junta o veredito em cache e 4 chamadas novas por item de calibração (`calibration.variance_repeats`), 5 vereditos por item. Em `eval/reports/2026-12-10_9b94254_1797da173f2e_judge-variance.md`: kappa por rodada de 0,789 a 0,890 (média 0,849); 4 de 40 itens mudam de veredito (c-008, c-011, c-012, c-030); o voto da maioria dá acurácia 92,5% e kappa 0,839; as 13 respostas não fiéis são detectadas em todas as rodadas. O c-029 é reprovado nas 5 (alarme falso estável). O relatório fica fora do gate (sufixo `_judge-variance`). | `eval/judge_variance.py`, `config/eval.yaml` |
| 77 | **Faithfulness no gate, com folga** (dono, 2026-12-11): com a concordância das decisões 75 e 76, a decisão 64 é revogada. `judge.faithfulness` entra em `eval/thresholds.yaml` com um `min` abaixo do valor do relatório, com folga para a variação medida (numa rodada o juiz reprova de 2 a 4 respostas fiéis). O answer relevancy continua só indicativo, porque não tem calibração humana. Consequência: o gate só passa com um relatório rodado com `--judge`. | ADR-005, `eval/thresholds.yaml` |
| 78 | **Limiares do gate** (dono, 2026-12-11): gate de regressão, com cada limite um pouco abaixo de `eval/reports/2026-12-10_6d4d6ce_1797da173f2e.md` e a folga contada em perguntas. 9 métricas: `article_recall@5` e `unit_recall@5` min 0,92; `article_mrr` min 0,87; `abstention_accuracy` min 0,95; `false_abstention_rate` max 0,07; `answered_citing_expected` min 0,89; `citations_valid` min 0,97; `citations_invalid` max 0,02; `judge.faithfulness` min 0,88. Ficam fora: answer relevancy, recall@1 e @3, pool recall e citações imprecisas. Proposta e justificativa no PR #17. | `eval/thresholds.yaml` |
| 79 | **README final** (dono, 2026-12-17): a seção `## Results` só traz números de relatório, e o `test_readme_numbers.py` confere, além do link para `eval/reports/`, que o relatório existe e contém cada número. As limitações ficam nas seis do plano, em cinco linhas curtas. Descrição do repositório no GitHub sem "tracing" (a Fase 6 não foi feita) e topics adicionados. | `README.md`, PR #19 |

---

## Contexto

O repositório está praticamente vazio: tem 1 commit inicial, `.gitignore` (template Python), `.env.example` e `config/default.yaml` já esboçados. O objetivo é um RAG de portfólio sobre a REN 1.000/2021 com citação obrigatória por dispositivo, abstenção e avaliação reprodutível. O plano segue as fases 0–8 do pedido. **Execução direta, uma fase por vez.** Cada fase vai numa branch `phase-N`, segue com push e PR, e o CI precisa ficar verde. Você revisa e faz o merge. A passada do revisor (Edna) no fim de cada fase é opcional.

### Fonte do corpus (correção de premissa)

- A fonte oficial é o **leis.org/aneel**: o site do governo redireciona para lá. O insumo principal é `data/raw/ren1000.html`, um snapshot manual. O PDF exportado em `data/raw/*.pdf` serve só de referência para conferência humana.
- **Versionamos SOMENTE o recorte `data/raw/ren1000_law_content.html`.** É o `#law-content` sem template, scripts, figuras e lista de normas relacionadas, e **a ingestão parte dele**. O HTML completo e o PDF ficam fora do git. O recorte é gerado por `python -m aneel_rag.ingest.extract_law_content` a partir do HTML completo, e esse passo é determinístico.
- `data/raw/SOURCE.md` (commitado) registra a URL, a data do snapshot, o SHA-256 do HTML completo, o do recorte e o do PDF, e a última REN anotada (hoje a 1162/2026, de 02/06/2026). O **SHA-256 do corpus** é o do recorte, e é esse que entra no relatório de avaliação.

### O que a inspeção do HTML mostrou (só leitura, com bs4 e lxml temporários via `uv run --no-project`)

- **O texto da norma fica em `div#law-content.aneel-content`.** É texto plano separado por `<br><br>`, sem um elemento por dispositivo. Só o artigo e os títulos têm marcação:
  - artigo: `<span class="artigo" data-summary-type="article" data-summary-id="article23">Art. 23</span>`
  - títulos: `<span class="titulo" data-summary-type="title">` com "TÍTULO I<br>PARTE GERAL", Capítulo, Seção.
- **Contagens:** 745 spans de artigo, com 744 IDs únicos (`article157` aparece duas vezes). O último é o Art. 679. Há 42 artigos com letra (`48-A`, `96-A`…). Alguns IDs têm sujeira, como `article675.` ou `article371-A ` com espaço, e precisam ser normalizados.
- **Texto superado:** vem em `<s>…</s>`. São 170 ocorrências, sendo 28 delas artigos inteiros riscados, o que explica o `article157` duplicado.
- **Texto vigente alterado ou incluído:** vem em `<b>…</b>` (fonte azul na tela). São 363 `<b>` na área da norma; 339 trazem "(Redação dada pela Resolução Normativa nº X)". Os demais são inclusões sem anotação ou notas.
- **Revogação:** o texto riscado (`<s>§ 2º …</s>`) vem seguido de "(Revogado pela Resolução Normativa nº 1059/2023)" fora do `<s>`. São 12 casos. Ou seja, um dispositivo revogado é um `<s>` sem substituto e com essa anotação.
- **Notas de vigência:** "(Vide Despacho nº 1.731/2025 …)", "(Vide afastamento do desconto …)" e "(Suspensos os efeitos … Despacho nº 2006/2024)" aparecem no preâmbulo e no meio de dispositivos. Elas viram metadado `notes` do unit, e não texto de busca.
- **Anotações e links:** as anotações têm links `a.link_law` com `data-original-title` (data e ementa da norma alteradora). Com isso dá para preencher `amended_by` com número e data.
- **Fim do texto normativo:** depois do Art. 679 vêm assinatura, notas do DOU, Anexos I–IV (contratos e formulários), 2 tabelas (`table-wrapper`, uma delas uma tabela de prazos, por exemplo "art. 76, § 5º | 10 dias úteis") e, ainda dentro de `#law-content`, a **lista de normas relacionadas**, com lixo de template ("SELECT status_consolidacao FROM leismeta…"). Esse bloco precisa ser cortado.
- **Figuras:** há 28 `<img>`, com arquivos em `data/raw/ren1000_files/`, como `RESNORM-1000-2021+figura+N.png`. Provavelmente são fórmulas, e o conteúdo delas não está no texto.
- **Não existe número de página no HTML, e não vamos mapear o PDF (D13).** O campo `page` vira `source_anchor` (o id do artigo e o ordinal do dispositivo). Os artigos têm `id="article1º"` no DOM salvo. Na Fase 1 verifico se `<URL>#article23` (com percent-encoding de `º`) rola até o artigo no leis.org ao vivo. Se rolar, cada unit ganha também `source_url` clicável; se não, fica só o `source_anchor`, e o motivo vai para o ADR-002.
- **Ambiente:** o Python do sistema é 3.14 e o uv 0.12.5 está instalado. Docker: você disse que está instalado, mas ainda não aparece no PATH desta sessão; confiro na Fase 0. `make` e `gh` **não** estão no PATH (veja D2 e D10).

---

## Decisões técnicas (viram ADRs)

| ADR | Decisão |
|---|---|
| 001 | **uv** com env próprio do projeto (`.venv` local) e **Python 3.12** fixado em `.python-version` e `requires-python = ">=3.12,<3.13"`, por compatibilidade com torch, FlagEmbedding e RAGAS. O `uv.lock` é commitado. |
| 002 | **Parsing estrutural sobre o HTML** e chunking estrutural. O parser usa a marcação real: âncoras `span.artigo` e `span.titulo`, `<s>` para texto superado ou revogado e `<b>` para texto vigente alterado ou incluído. A regex fica só para o que não tem marcação (§, inciso, alínea, anotações). Chunk: um por artigo; artigos longos são divididos por § com prefixo de caput e caminho hierárquico. O chunking fixo com overlap existe só para a ablação. O ADR registra por que HTML em vez de PDF: há marcação semântica de vigência, e o PDF exigiria detectar o risco por geometria e juntar o número do artigo por posição. |
| 003 | Busca híbrida com Qdrant (denso + esparso do bge-m3), fusão RRF nativa (`prefetch` e `FusionQuery(RRF)`) e cross-encoder de top-20 para top-5. Por padrão, o filtro de payload exclui `status=revoked` e `doc_type=annex`. |
| 004 | Validação determinística e política de citação conforme D6 (detalhada na Fase 3). |
| 005 | O CI fica leve: ruff, pytest com fixtures HTML, Qdrant `:memory:` e embeddings fake, sem modelos e sem LLM. A avaliação completa roda localmente e o relatório é commitado. |
| 006 | `LLMProvider` como protocolo, com a fábrica `get_chat_model(role, cfg)`, onde `role` é `generator` ou `judge`, devolvendo `ChatOpenAI(base_url, api_key, model)`. Gemini e llama.cpp diferem só na config. A saída estruturada usa `json_schema`, com fallback para `json_mode` e validação Pydantic. **Modelos:** o `generator` é `gemini-3.8-flash` (GA, ID fixo) e também é usado em `grade_context` no MVP; o `judge` é `gemini-3.1-pro-preview`. O ADR registra: por que o juiz é um Pro em preview (não existe Pro estável atual); o risco (o ID pode mudar ou ser descontinuado, e o comportamento pode variar); e as mitigações (cache do juiz por `judge_model_id`, calibração juiz × humano, e o ID gravado em todo relatório). **É proibido usar aliases `-latest`**: o `settings.py` rejeita qualquer ID de modelo que termine em `-latest` (com teste). |
| 008 | Gerador local: Qwen3.6-35B-A3B no llama.cpp, fixado por SHA-256 do GGUF, quantização e build; escolhido por piloto com relatório (decisão 48). |

**Config vs. env:**
- `config/*.yaml` guarda tudo o que afeta resultado: k, modelos (`generator: gemini-3.8-flash`, `judge: gemini-3.1-pro-preview`), estratégia de chunking, temperatura, limites de quote e prompts versionados.
- `.env` guarda só segredos e endpoints. Os nomes de modelo saem do `.env`, e o `.env.example` é atualizado.
- O `confighash` é o SHA-256 do yaml resolvido (sem segredos), somado ao hash dos prompts e ao SHA-256 do corpus.

## Estrutura de diretórios

```
src/aneel_rag/{config,ingest,chunking,retrieval,graph,llm,observability,api}/   # src layout
eval/{dataset.jsonl,draft_questions.py,run_eval.py,metrics.py,ragas_metrics.py,thresholds.yaml,reports/}
config/{default.yaml, ablations/*.yaml, providers/*.yaml}
prompts/{grade_context.md,generate.md,draft_questions.md}
app/demo.py
tests/{fixtures/html/,unit/}
data/raw/{ren1000.html, ren1000_files/, *.pdf}               # fora do git
data/raw/{ren1000_law_content.html, SOURCE.md}               # versionados
data/{processed/,cache/}                                      # ignorados
docs/adr/
docker-compose.yml  Makefile  .pre-commit-config.yaml  .github/workflows/ci.yml  pyproject.toml
```

`.gitignore`: acrescentar `data/raw/*`, `!data/raw/SOURCE.md`, `!data/raw/ren1000_law_content.html`, `data/processed/`, `data/cache/` e `.venv/`. Os recortes do HTML usados como fixture ficam em `tests/fixtures/html/` e são versionados, já que o texto da norma é público.

---

## Fase 0 — Scaffold

**Arquivos:**
- `pyproject.toml`, `uv.lock`, `.python-version` (3.12)
- `src/aneel_rag/**/__init__.py`
- `src/aneel_rag/config/settings.py`
- `.pre-commit-config.yaml`: ruff, ruff-format, **gitleaks**, end-of-file e trailing-whitespace
- `.github/workflows/ci.yml`, `Makefile`, `docker-compose.yml`
- `tests/unit/test_config.py`
- `docs/adr/001-dependency-manager.md`
- `README.md` provisório com o aviso de projeto pessoal
- `data/raw/SOURCE.md`
- ajustes no `.gitignore` e no `.env.example`

Componentes:
- `settings.py`: lê o yaml, valida com Pydantic e sobrepõe os segredos vindos do env com pydantic-settings. Também expõe `config_hash()` e `corpus_sha256()`.
- `docker-compose.yml`: só o Qdrant (versão fixada e volume nomeado). O Langfuse é Cloud, não entra no compose.
- Grupos de dependências: `ml` (torch CPU e FlagEmbedding), `eval` (ragas) e `demo` (gradio). O CI usa `uv sync --frozen` sem esses grupos.
- **PyTorch só CPU:** `[[tool.uv.index]] name="pytorch-cpu" url="https://download.pytorch.org/whl/cpu" explicit=true` e `[tool.uv.sources] torch = { index = "pytorch-cpu" }`, para nunca baixar CUDA.
- **O Makefile é a única fonte de tarefas** (o `make` será instalado via winget). Ele chama `uv run python -m …` e não usa recursos específicos de shell, para rodar no Git Bash e no CI.
- **Smoke test dos modelos** (`tests/smoke/test_llm_models.py`, marcado `@pytest.mark.smoke` e pulado no CI e sem `LLM_API_KEY`): lista `GET /models` no endpoint e falha se o `generator` ou o `judge` configurados não existirem. Alvo: `make smoke`.
- **PRs:** a branch `phase-N` vai por push e o PR é aberto por mim via `gh pr create`, com a descrição padronizada em `.github/pull_request_template.md` (Resumo, Arquivos, Critérios de aceite com checkboxes, Como verificar, Fora de escopo).

**Aceite:**
- [ ] `uv sync` cria o `.venv` com o Python 3.12 (`uv run python --version` mostra 3.12.x); `uv run pytest`, `ruff check` e `ruff format --check` passam.
- [ ] `pre-commit run --all-files` passa, **incluindo o gitleaks**.
- [ ] `make help` lista os alvos setup, ingest, index, serve, eval, eval-gate, test e lint.
- [ ] `docker compose up -d qdrant` sobe e `curl localhost:6333/readyz` responde.
- [ ] `SOURCE.md` tem URL, data, SHA-256 do HTML completo e do PDF e a última REN anotada. O SHA do recorte entra na Fase 1, quando o recorte for gerado. Um teste confere os SHAs dos arquivos que existirem localmente; no CI, só o do recorte, a partir da Fase 1.
- [ ] `uv pip list` mostra o torch com o sufixo `+cpu`, e nenhum pacote `nvidia-*` está instalado.
- [ ] `make smoke` passa localmente com o `gemini-3.8-flash` e o `gemini-3.1-pro-preview` presentes no endpoint, e é pulado no CI.
- [ ] Fluxo: branch `phase-0`, depois push e PR, com o CI verde.

## Fase 1 — Ingestão + parser (HTML)

**Arquivos:**
- `src/aneel_rag/ingest/{html_load.py, segment.py, vigencia.py, parser.py, annotations.py, models.py, report.py, __main__.py}`
- `tests/fixtures/html/*.html`: recortes reais e curtos do `#law-content`
- `tests/unit/test_parser.py`

Pipeline (o desenho final só é fechado depois da inspeção detalhada no início da fase, que vai documentar a marcação no ADR-002):
1. **`extract_law_content` e `html_load`:** o primeiro passo, rodado uma única vez, gera o recorte versionado a partir do HTML completo. Ele isola `#law-content`, remove os `<img>`, `<script>` e o template, e corta o bloco de normas relacionadas e o lixo SQL, com o corte ancorado na assinatura e no fim do último anexo. As figuras viram marcadores `[FIGURA: nome]`. O `html_load` lê **só o recorte**. Há uma asserção de que nenhum unit contém `SELECT `.
2. **`segment`:** percorre os nós em ordem de documento e gera um fluxo de segmentos `{text, kind: plain|struck|bold, anchor}`, tratando `<br><br>` como separador de dispositivo e preservando o texto dos links.
3. **`vigencia`:** classifica cada segmento.
   - `<s>` seguido de uma versão em `<b>` com o mesmo rótulo (§ 2º, IV…) é **superado**: o texto é descartado e contado no relatório.
   - `<s>` seguido de "(Revogado pela …)" vira `status: revoked`. O texto é guardado no unit, mas não entra no índice padrão.
   - `<b>` é vigente. Com "(Redação dada…)" o status é `amended`; sem anotação, `added`.
   - Um artigo inteiro dentro de `<s>`, como o caso do `article157`, é tratado pela mesma regra no nível do artigo.
4. **`parser`:** máquina de estados.
   - Os níveis Título, Capítulo, Seção e Subseção vêm de `span.titulo`, e o Art. vem de `span.artigo`, com o ID normalizado (`article371-A ` vira `art-371-a`).
   - Os §, "Parágrafo único", incisos (`^[IVXLC]+\s*[-–]`) e alíneas (`^[a-z]\)`) saem por regex no início do segmento.
   - IDs: `art-23`, `art-23-p1`, `art-23-pu`, `art-23-inc-II`, `art-23-p1-inc-II-al-a`.
   - Anexos: `annex-I` e afins, com `doc_type: annex`. As tabelas viram texto por linha, e as figuras viram `has_figure: true` com o nome do arquivo.
5. **`annotations`:** extrai `amended_by: [{norma, data}]` a partir das anotações e do `data-original-title` dos links, e `notes: [str]` a partir dos "Vide" e "Suspensos os efeitos". Tudo é removido do texto buscável.
6. **Saídas:**
   - `data/processed/units.jsonl`, com `id`, `hierarchy_path`, `text`, `source_anchor`, `source_url` (se a âncora funcionar), `doc_type: norm|annex`, `status: active|amended|added|revoked`, `amended_by`, `notes` e `has_figure`;
   - `data/processed/manifest.json`, com o SHA-256 do corpus, a data, a versão do parser e as notas do preâmbulo;
   - `data/processed/ingest_report.md`.
7. **Relatório de sanidade conferível contra a fonte**, com cada contagem de saída ao lado da contagem bruta no HTML:

   | Saída do parser | Contagem bruta no HTML |
   |---|---|
   | artigos | spans `span.artigo` (745) |
   | unidades riscadas descartadas | `<s>` (170) |
   | `amended` | ocorrências de "Redação dada" (339 dentro de `<b>`) |
   | `revoked` | "Revogado pela" (12) |

   O relatório também traz:
   - **lacunas e duplicatas** na sequência 1–679 (com sufixos -A), explicadas;
   - a lista de todos os revogados e de todas as notas de vigência;
   - uma amostra de 10 unidades com seed fixa, com o `source_anchor`, para você abrir no navegador.

**Aceite:**
- [ ] Os testes de fixture passam com recortes reais para: artigo simples; artigo com §§ e incisos; dispositivo alterado (`<s>` + `<b>` com "Redação dada", onde só a versão nova sobrevive); dispositivo revogado; artigo inteiro riscado; inclusão em `<b>` sem anotação; artigo com letra (`-A`); nota "Suspensos os efeitos".
- [ ] Nenhum ID duplicado entre os units não revogados.
- [ ] Nenhum texto de `<s>` aparece em units `active`, `amended` ou `added` (teste de propriedade).
- [ ] Nenhum unit contém "SELECT", "Norma revogada" ou "Norma em vigor" (as sobras da lista de normas relacionadas).
- [ ] As contagens do relatório batem com as contagens brutas, ou a diferença vem explicada linha a linha.
- [ ] A ingestão é idempotente: o `units.jsonl` sai byte a byte igual entre duas execuções.

## Fase 2 — Chunking + indexação + retrieval

**Arquivos:**
- `src/aneel_rag/chunking/{structural.py, fixed.py, models.py}`
- `src/aneel_rag/retrieval/{embedder.py, index.py, retriever.py, reranker.py, modes.py, query.py}`
- `tests/unit/{test_chunking.py, test_retriever_inmemory.py}`
- `docs/adr/002-*.md`, `docs/adr/003-*.md`

Componentes:
- **Chunk:** `chunk_id`, `text` (com o prefixo do caminho e do caput), `unit_ids[]`, `article_id`, `doc_type`, `status` e `strategy`.
- **`embedder`:** `BGEM3FlagModel` gera o vetor denso e os pesos léxicos (que viram o vetor esparso). Tem cache em disco por hash do chunk e roda em lote.
- **`index`:** coleção com o vetor denso `dense` (1024, cosseno) e o esparso `sparse`. Cria índices de payload em `status` e `doc_type`.
- **`retriever`:** os modos `dense | sparse | hybrid | hybrid+rerank` vêm da config. Por padrão filtra `status != revoked` e `doc_type == norm`, com flags para incluir anexos e revogados.

**Aceite:**
- [ ] Testes de chunking: todo chunk estrutural tem o caminho e o caput, a união dos `unit_ids` cobre 100% dos units indexáveis, e o chunk fixo respeita o tamanho e o overlap.
- [ ] Um teste do retriever com Qdrant `:memory:` e embedder fake roda os 4 modos e confirma que os filtros padrão excluem revogados e anexos.
- [ ] Localmente, `make index` indexa o corpus no Qdrant do Docker.
- [ ] Smoke test: `python -m aneel_rag.retrieval.query "…" --mode …` funciona nos 4 modos.

## Fase 3 — Grafo LangGraph + validação + abstenção

**Arquivos:**
- `src/aneel_rag/graph/{state.py, nodes.py, build.py, schemas.py, citations.py}`
- `src/aneel_rag/llm/{provider.py, factory.py}`
- `prompts/*.md`
- `tests/unit/{test_validate_citations.py, test_graph_routing.py}`
- `docs/adr/004-*.md`, `docs/adr/006-*.md`

Desenho:
- **Estado:** `TypedDict` com `question`, `trace_id`, `retrieved`, `reranked`, `context_sufficient`, `answer`, `validation`, `attempts` e `final`.
- **Nós:** `retrieve → rerank → grade_context → (generate | abstain)`, depois `generate → validate_citations → (END | generate [1 retry com os erros] | abstain)`.
- **`AnswerSchema`:** `answer`, `citations: [{unit_id, quote}]` e `abstained`. Uma resposta não abstida com `citations` vazia é inválida.
- **Política D6 em `citations.py`:**
  - a quote tem **20 a 300 caracteres**;
  - a quote precisa ser **substring normalizada** do texto do unit citado (NFKC, casefold, espaços colapsados, aspas e travessões unificados);
  - o `unit_id` precisa estar no contexto recuperado;
  - o **unit mais específico** é exigido. Citar o artigo só é preciso quando a quote está no caput. Citar o artigo com uma quote que está num § ou inciso é **aceito, mas marcado `imprecise`**;
  - o resultado é `valid | imprecise | invalid` por citação.
- **`abstain`:** devolve a mensagem padrão e os 3 trechos mais próximos.

**Aceite:**
- [ ] O teste de `validate_citations` cobre: ID inexistente; ID fora do contexto; quote com espaços ou aspas diferentes (válida); quote parafraseada (inválida); quote com menos de 20 ou mais de 300 caracteres (inválida); citação ao artigo com quote do caput (válida); citação ao artigo com quote de § (imprecisa).
- [ ] O teste do grafo usa LLM fake e cobre os 4 caminhos: sucesso; contexto insuficiente que leva a abstain; falha seguida de retry com sucesso; duas falhas que levam a abstain.
- [ ] A troca de provider por config é testada com duas configs.
- [ ] Smoke test local com o `gemini-3.8-flash`: uma pergunta respondível retorna citação válida, e uma pergunta fora do escopo se abstém.

## Fase 4 — Dataset (termina com uma PARADA para você validar)

**Arquivos:** `eval/schema.py`, `eval/dataset.jsonl`, `eval/draft_questions.py`, `eval/validate_dataset.py`, `eval/VALIDATION_GUIDE.md`, `prompts/draft_questions.md` e `tests/unit/test_dataset_schema.py`.

- **Geração:** são **90 candidatas em 3 lotes de 30**. A distribuição total é 30 `factual_single`, 20 `multi_article`, 20 `deadline_or_value` e 20 `unanswerable`, e cada lote é estratificado. A amostragem dos units é por seed e por Título.
- **Status:** todas as candidatas entram com `status: draft` e `validated_by: null`.
- **`unanswerable` como quase-acerto:** cada uma é gerada a partir de um unit real, com um tema da norma e uma pergunta vizinha cuja resposta não está na norma. O `notes` registra o unit de origem e por que a pergunta é irrespondível. O guia de validação traz o critério "nunca absurda".
- **Regra do VALIDATION_GUIDE:** nas perguntas `deadline_or_value`, os `expected_unit_ids` **sempre apontam para o dispositivo no artigo**, nunca para a tabela de prazos depois do Art. 679. O `validate_dataset.py` rejeita IDs `annex-*` nessa categoria.
- **Meta:** pelo menos 50 `validated`. A Fase 5 só avalia com as validadas e avisa se houver menos de 50.

**Aceite:**
- [x] O script gera um lote de 30 com a distribuição correta, todas como draft. Um teste garante que ele não consegue escrever `validated`.
- [x] `validate_dataset.py` passa: schema ok, `expected_unit_ids` existentes, IDs únicos, nenhum `validated` sem `validated_by`.
- [x] **PARADA**: você valida as perguntas antes da Fase 5.

## Fase 5 — Avaliação completa + ablações + eval-gate

**Arquivos:**
- `eval/metrics.py`
- `eval/ragas_metrics.py`: juiz `gemini-3.1-pro-preview` e embeddings bge-m3 locais
- `eval/run_eval.py` e `eval/gate.py`
- `config/ablations/{dense,hybrid,hybrid_rerank,fixed_chunking}.yaml`
- `eval/thresholds.yaml` (vazio, com TODO)
- `tests/unit/test_metrics.py`
- `docs/adr/005-*.md`

Métricas:
- **Principais:** recall@k e MRR **no nível de artigo**.
- **Secundárias:** recall@k e MRR no nível de unit.
- Taxas de citações `valid`, `imprecise` e `invalid`.
- Acurácia de abstenção nas `unanswerable` e taxa de falsa abstenção.
- Faithfulness e answer relevancy (RAGAS).

Relatório:
- Sai em `eval/reports/YYYY-MM-DD_<sha>_<confighash>.{md,json}`.
- Contém: **o SHA-256 do corpus**, o N de validadas usadas e o N de drafts ignoradas, os modelos e as versões das bibliotecas, e a tabela de ablação.

**Cache do juiz:**
- Cada avaliação do juiz é gravada em `data/cache/judge/<sha256>.json`, com a chave sendo o hash de (`question`, `answer`, `contexts`, `judge_model_id`).
- O relatório informa o diretório do cache, quantos acertos e quantas chamadas novas houve, e o hash do manifesto do cache.

**Calibração do juiz:**
- `eval/make_calibration.py` gera `eval/judge_calibration.jsonl` com cerca de 20 respostas reais da config principal. Cada item tem `question`, `answer`, `contexts`, `faithful: null` e `status: draft`.
- Você rotula `faithful: true/false` e marca `validated`, como no dataset.
- O relatório inclui a **concordância juiz × humano** (acurácia e kappa de Cohen) só sobre os itens validados, com o N. Sem itens validados, aparece "TBD".

**Escopo das ablações:** `dense`, `hybrid`, `hybrid+rerank` e `fixed` medem **só retrieval** (recall e MRR determinísticos, sem LLM). O pipeline completo (geração, validação de citações, abstenção) e o **RAGAS com juiz rodam só na config principal**.

Gate: `make eval-gate` falha explicitamente enquanto `thresholds.yaml` estiver vazio.

**Aceite:**
- [ ] Os testes das métricas com valores calculados à mão passam no CI, incluindo a concordância e o kappa.
- [ ] Rodar a avaliação duas vezes seguidas: a segunda faz 0 chamadas novas ao juiz (100% de acerto no cache, mostrado no relatório).
- [ ] `judge_calibration.jsonl` é gerado só com drafts. **PARADA** para você rotular, e depois o relatório mostra a concordância.
- [ ] O primeiro relatório real é gerado e commitado.
- [ ] Você define os limiares, e então o gate fica reproduzível.

## Fase 6 — Observabilidade + API + demo (OPCIONAL, fora do corte de publicação)

**Arquivos:**
- `src/aneel_rag/observability/{tracing.py, logging.py}`: callback do Langfuse **Cloud** quando `LANGFUSE_ENABLED=true`, senão um no-op. Os logs saem em JSON com `trace_id`.
- `src/aneel_rag/api/{app.py, schemas.py}`: `POST /ask` e `GET /health`.
- `app/demo.py`.
- `tests/unit/test_api.py`.

**Aceite:**
- [ ] Com `LANGFUSE_ENABLED=false` não há chamada de rede (teste).
- [ ] Com o Langfuse ligado, um trace com spans por nó aparece no Langfuse Cloud (verificação manual).
- [ ] `make serve` sobe a API, e `curl /ask` devolve a resposta e o `trace_id`.

## Fase 7 — README final

O README cobre:
- o problema;
- a arquitetura, com diagrama Mermaid;
- as decisões, com links para os ADRs;
- como rodar;
- os resultados, só com números de relatório e link para ele;
- as limitações: o leis.org é a plataforma oficial da ANEEL, mas **o texto compilado não substitui a publicação no DOU**; o **snapshot é datado** (data e SHA no `SOURCE.md`); o conteúdo das figuras e fórmulas não está no texto; o parser é heurístico para §, inciso e alínea; o dataset é pequeno; há um juiz LLM;
- o aviso de projeto pessoal;
- a seção "Sobre (PT-BR)".

**Aceite:**
- [ ] O teste `test_readme_numbers.py` olha **só a seção `## Results`** e só **padrões de métrica** (`\d+(\.\d+)?\s*%` e decimais como `0.83`). Ele falha se a linha não tiver link para `eval/reports/`. Números comuns (Art. 679, N=52) não disparam.

## Fase 8 (bônus) — llama.cpp local

Entram `config/providers/local.yaml`, `eval/compare_providers.py` e um relatório comparativo de qualidade, latência (p50 e p95) e custo, todos com o mesmo dataset.

**Aceite:**
- [ ] A suíte roda com `--config config/providers/local.yaml`, e o relatório sai em `eval/reports/`.

---

## Riscos técnicos e mitigação

| Risco | Mitigação |
|---|---|
| Os dispositivos não têm marcação: o texto é plano, separado por `<br><br>` | Segmentar por `<br><br>` e ancorar a regex no início do segmento. Fixtures reais por variante. Teste de propriedade: cada segmento vigente pertence a exatamente um unit. |
| Parear `<s>` superado com o `<b>` substituto errado | Parear pelo rótulo (§ Nº, inciso romano, alínea) dentro do mesmo artigo. O relatório lista os pares e os `<s>` órfãos (estes devem ser só os revogados). |
| `<b>` usado para outras coisas (notas "Vide", destaques) | Classificar pelo conteúdo: um `<b>` que começa com "(Vide" ou "(Suspens" vira nota. O relatório lista todos os `<b>` sem "Redação dada" (cerca de 24) para revisão manual. |
| Fim do texto normativo mal cortado: o lixo de normas relacionadas e o SQL entram | Corte por âncora e asserções de conteúdo proibido nos testes. |
| Ordem de anexos estranha (o texto cita "ANEXO IV" antes do Anexo I) | Detectar o cabeçalho de anexo só depois do Art. 679 e da assinatura. |
| Figuras e fórmulas (28 imagens) sem texto | Flag `has_figure`. Declarar a limitação. O dataset evita perguntas cuja resposta esteja só numa figura. |
| A âncora `#article23` não funcionar no site ao vivo (renderização via JS, `º` na URL) | Verificar na Fase 1. Se falhar, fica só o `source_anchor` e o motivo é documentado. |
| Snapshot manual desatualiza | `SOURCE.md` com data, SHA e última REN. O relatório amarra as métricas ao SHA do corpus. |
| Embedding do bge-m3 em CPU lento | Cache por hash do chunk e lotes. A ablação reaproveita os embeddings. |
| Python 3.14 do sistema | O `.venv` do projeto fica fixado no 3.12 via uv. |
| Saída estruturada do Gemini via endpoint OpenAI-compat | `json_schema` com fallback para `json_mode`, validação Pydantic e retry de parse separado do retry de citação. |
| O juiz em preview (`gemini-3.1-pro-preview`) mudar ou sumir (risco aceito) | ID fixo e sem `-latest`. Cache por `judge_model_id`. Calibração juiz × humano. O ID entra em todo relatório. O smoke test detecta o sumiço do modelo. Trocar o juiz invalida a comparação, e o relatório registra isso. |
| Cota e rate limit do Gemini | Concorrência limitada, backoff e cache por (pergunta, confighash). |
| Instabilidade de API do RAGAS e LangGraph | Versões fixadas no lock e RAGAS isolado num adaptador. |

---

## Decisões resolvidas
D1 Docker instalado · D3 gerador `gemini-3.8-flash` e juiz `gemini-3.1-pro-preview` · D4 a fonte é o leis.org (HTML) · D5 anexos parseados com `doc_type: annex` e fora do retrieval padrão · D6 quote de 20 a 300 caracteres e unit mais específico, com `imprecise` · D7 artigo como métrica principal, unit como secundária, MRR nos dois · D8 90 candidatas em 3 lotes de 30, meta de pelo menos 50 validadas · D9 Langfuse Cloud (free) · D10 PR por fase com gitleaks · D11 execução direta.

D2 `make` via winget, Makefile como única fonte · D10b `gh` instalado por você, PRs abertos por mim com template · D12 só o recorte `ren1000_law_content.html` é versionado · D13 sem página do PDF, com `source_url` se a âncora funcionar.

Ajustes da aprovação: ablações só de retrieval; torch CPU; smoke test de modelos; limitações do README reescritas; regra de `deadline_or_value` no guia; Fase 6 opcional; `test_readme_numbers` restrito.

## Verificação ponta a ponta (depois da Fase 6)

1. `uv sync --all-groups`, depois `make ingest` e conferir `ingest_report.md` (contagens contra o HTML e 10 amostras abertas no navegador).
2. `docker compose up -d qdrant`, depois `make index` e `python -m aneel_rag.retrieval.query "…" --mode hybrid+rerank`.
3. `make serve`, depois `curl -X POST /ask` com uma pergunta respondível (espera citação válida) e outra fora do escopo (espera abstenção).
4. `make eval`, que gera o relatório com o SHA do corpus, e depois `make eval-gate`.
5. O PR da fase fica com o CI verde, sem download de modelos.
