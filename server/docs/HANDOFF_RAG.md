# HANDOFF — Camada de RAG (Avaliação de Redações)

Este documento explica como operar e **portar** a camada de RAG que fundamenta a
avaliação de redações com referências corrigidas por humanos. Tudo foi escrito
para o cliente poder **trocar o banco vetorial e/ou o modelo de embedding** sem
mexer nos agentes de avaliação.

## 1. O que a RAG faz

Antes de cada chamada à LLM de correção, o sistema recupera **redações do mesmo
tema já corrigidas por humanos** e injeta, como _calibragem_, a nota e a
justificativa daquela competência. A recuperação é por similaridade do **texto
da redação** (redação-nova × redações-de-referência); as notas e justificativas
viajam como _payload_ (não entram no vetor).

- Filtro **duro por tema** (chave normalizada) antes da similaridade.
- Piso de similaridade; se nada passa, **não injeta nada** (corrige como sem RAG).
- C1–C5 recebem só a fatia da própria competência; o juiz C6 recebe o scorecard
  completo. C2 (confirmação de zero) e C5 (calibragem) **não** recebem RAG.

A RAG é **opcional**: com `RAG_ENABLED=false` (padrão) o comportamento é idêntico
ao anterior. As referências RAG são internas ao pipeline; a API pública não aceita
`rag_references` no corpo da requisição.

## 2. Arquitetura (onde está o quê)

Pacote portátil: `Codigo/server/app/rag/`

| Arquivo                              | Papel                                                                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| `interfaces.py`                    | **O contrato.** `EmbeddingProvider` e `VectorStore` (Protocols) + `ReferenceRecord` / `RetrievedReference`. |
| `embeddings/bge_m3.py`             | Implementação padrão de embedding (BGE-m3 local).                                                                      |
| `vectorstores/qdrant_store.py`     | Implementação padrão de banco vetorial (Qdrant).                                                                       |
| `retriever.py`                     | Compõe embedder + store; aplica filtro de tema + piso + top-K.                                                           |
| `factory.py`                       | Escolhe as implementações a partir das settings.                                                                        |
| `formatting.py` / `theme_key.py` | Renderização do bloco de calibragem / normalização do tema.                                                           |

Os agentes (`app/adapters/competency/c1..c6`) só conhecem o `Retriever` e o
formatador — nunca o Qdrant nem o sentence-transformers diretamente.

## 3. Subir a RAG (ambiente padrão)

Pré-requisitos: Docker + o backend Python (`Codigo/server`).

Para deploy sem RAG, instale apenas `Codigo/server/requirements.txt` e mantenha
`RAG_ENABLED=false`. O backend não precisa de Qdrant nem de `sentence-transformers`.

```bash
# 1. Dependências opcionais da RAG (inclui torch via sentence-transformers — ~2GB)
cd Codigo/server
pip install -r requirements-rag.txt

# 2. Banco vetorial (Qdrant) via Docker
docker compose up -d qdrant      # expõe 6333 (HTTP) e 6334 (gRPC), volume persistente

# 3. Ligar a RAG no .env do servidor
#    RAG_ENABLED=true
#    (demais defaults já servem; veja a tabela na seção 6)

# 4. Popular a base com as referências (PDFs -> .txt -> Qdrant)
#    (a) gere os .txt de referência com a skill "redacao-enem-preparacao"
#        a partir dos PDFs corrigidos -> scripts/input_referencias/
#    (b) ingira:
python scripts/ingest_rag.py     # cria a coleção e faz upsert
```

O **worker** (`python -m app.worker`) constrói o retriever uma vez no startup e o
reutiliza. Sem o worker, nada de RAG acontece (a correção é assíncrona).

## 4. Popular / atualizar a base com novos dados

A base é um **seed fixo, re-ingestível** (não cresce sozinha quando notas são
liberadas). Para adicionar/atualizar referências:

1. Para cada PDF de redação corrigida, gere um `.txt` de referência com a skill
   `redacao-enem-preparacao` (extrai tema, 5 notas humanas, 5 justificativas e
   transcreve a redação). Formato do arquivo:
   ```
   TEMA: ...
   NOTA_ESPERADA_TOTAL/C1..C5: ...
   JUSTIFICATIVA_C1: ...
   ...
   JUSTIFICATIVA_C5: ...
   REDACAO: ...
   ```
2. Coloque os `.txt` em `scripts/input_referencias/`.
3. `python scripts/ingest_rag.py` (idempotente: o id é derivado do nome do
   arquivo, então re-rodar **atualiza** em vez de duplicar).

Registros sem redação ou com notas ausentes/zeradas são **pulados** (uma
referência 0/0/0/0/0 seria uma âncora enganosa).

## 5. Trocar o **banco vetorial**

1. Implemente uma classe que satisfaça `VectorStore` (`app/rag/interfaces.py`):
   `ensure_collection`, `upsert(records, vectors)`, `search(vector, theme_key, k, score_floor, exclude_ids)`. Coloque em `app/rag/vectorstores/<seu_store>.py`.
   - `search` deve **filtrar por `theme_key`** (igualdade) antes de ranquear por
     similaridade, respeitar o `score_floor` e excluir `exclude_ids`.
   - Retorne `RetrievedReference` com `scores` e `justifications` no payload.
2. Registre-o em `factory.build_vector_store` sob um novo valor de
   `RAG_VECTOR_STORE` (ex.: `chroma`, `pgvector`).
3. Aponte `RAG_VECTOR_STORE=<seu_valor>` (+ host/porta/coleção) no `.env`.
4. Re-ingira (`ingest_rag.py`) para popular o novo banco.

Nada nos agentes muda.

## 6. Trocar o **modelo de embedding**

1. Implemente uma classe que satisfaça `EmbeddingProvider`: `embed_query`,
   `embed_documents`, e o atributo `dimension`. Em `app/rag/embeddings/`.
   - Para textos longos (redações ~1500–2500 tokens), escolha um modelo com
     contexto suficiente, senão a redação é truncada.
2. Registre-o em `factory.build_embedding_provider` sob um novo valor de
   `RAG_EMBEDDING_PROVIDER` (ex.: `gemini`, `openai`).
3. **Atenção à dimensão:** se a nova `dimension` for diferente, a coleção
   existente é incompatível. Recrie e reingira:
   ```bash
   python scripts/ingest_rag.py --recreate
   ```
4. Aponte `RAG_EMBEDDING_PROVIDER=<seu_valor>` e `RAG_EMBEDDING_MODEL=<id>` no `.env`.

### Settings (`app/core/config.py` / `.env`)

| Variável                         | Default                  | Significado                                  |
| --------------------------------- | ------------------------ | -------------------------------------------- |
| `RAG_ENABLED`                   | `false`                | Liga/desliga a injeção em runtime.         |
| `RAG_TOP_K`                     | `3`                    | Nº de referências por redação.           |
| `RAG_SCORE_FLOOR`               | `0.5`                  | Similaridade mínima (cosseno) para injetar. |
| `RAG_JUSTIFICATION_CHAR_LIMIT`  | `600`                  | Truncamento de cada justificativa no prompt. |
| `RAG_EMBEDDING_PROVIDER`        | `bge-m3`               | Qual `EmbeddingProvider` o factory monta.  |
| `RAG_EMBEDDING_MODEL`           | `BAAI/bge-m3`          | Id do modelo de embedding.                   |
| `RAG_VECTOR_STORE`              | `qdrant`               | Qual `VectorStore` o factory monta.        |
| `QDRANT_HOST` / `QDRANT_PORT` | `localhost` / `6333` | Conexão com o Qdrant.                       |
| `QDRANT_COLLECTION`             | `redacoes_referencia`  | Nome da coleção.                           |

## 7. Benchmark (RAG on/off) e cuidado com vazamento

O harness offline `scripts/correcao_redacoes.py` roda a mesma cascata sem
servidor/fila e compara com as notas humanas (`NOTA_ESPERADA_*`):

```bash
python scripts/correcao_redacoes.py --no-rag   # baseline (padrão)
python scripts/correcao_redacoes.py --rag      # com calibragem RAG
```

Gera `scripts/resultado.xlsx` com nota recebida × esperada e desvio.

**Vazamento:** o retriever exclui automaticamente a própria redação (id derivado
do nome do arquivo, `exclude_ids`). Ainda assim, para um benchmark honesto,
prefira avaliar redações que **não** estão na base de referência — com corpus
pequeno do mesmo tema, vizinhos quase idênticos inflam a aparente qualidade.

## 8. Diagnóstico rápido

- **"Sem injeção"** nos logs: tema da redação não bate com nenhum `theme_key` na
  base, ou nada passou o `RAG_SCORE_FLOOR`. Confira `ingest_rag.py` (mostra o
  `theme_key` de cada referência) e baixe o floor para testar.
- **Erro ao conectar no Qdrant**: `docker compose up -d qdrant` e confira
  `QDRANT_HOST/PORT`. O sistema degrada para "sem RAG" se o backend cair.
- **Dimensão incompatível**: trocou o embedding sem `--recreate`. Recrie a coleção.

## 9. Opções para ambiente de produção pago

O setup padrão (Qdrant self-hosted em Docker + BGE-m3 local) é **gratuito** e
suficiente para demo/TCC, mas tem lacunas de robustez: sem backup automático,
sem HA, sem monitoramento, dependente de um único container. Para uma empresa
que vai pagar por infraestrutura, seguem as opções avaliadas — a troca é só
configuração + (quando aplicável) uma nova classe `VectorStore`/
`EmbeddingProvider`, sem tocar nos agentes.

### Banco vetorial

| Opção | Prós | Contras |
|---|---|---|
| **Qdrant Cloud (managed)** — recomendado | Mesmo cliente/API do Qdrant self-hosted → **zero mudança de código**, só trocar host/porta/API key nas settings. Backup automático, réplicas, SLA. | Mais um vendor na fatura; preço escala com nº de vetores + RAM. |
| **pgvector (Postgres gerenciado)** | Menos peças móveis se a empresa já usa RDS/Cloud SQL/Supabase para o resto do sistema — um banco só, backup único, equipe já conhece SQL. | Exige implementar uma `VectorStore` nova (`app/rag/vectorstores/pgvector_store.py`), não é plug-and-play; performance de similaridade em escala grande é inferior a um vector DB dedicado. |
| **Pinecone** | Serviço mais "hands-off" do mercado, auto-scaling agressivo. | Filtro híbrido (por `theme_key`) menos flexível que Qdrant; custo por escrita/leitura pode surpreender com corpus que cresce rápido; lock-in de vendor. |

### Modelo de embedding

| Opção | Prós | Contras |
|---|---|---|
| **Gemini `text-embedding-004` / `gemini-embedding-001`** — recomendado | A empresa já paga Gemini para a correção → mesma API key, mesmo billing. Remove a dependência de `sentence-transformers`/torch (~2GB) e de CPU/GPU dedicada só para embeddings. | Latência de rede por chamada (vs. BGE-m3 local, que é in-process); precisa lidar com rate limit da API em picos de ingestão. |
| **OpenAI `text-embedding-3-large`** | Boa qualidade de recuperação em português. | Mais um contrato/fatura separado da Gemini; sem ganho claro sobre Gemini para textos longos em PT. |
| **Voyage AI (`voyage-3`)** | Especializado em recuperação semântica de textos longos/domínio; usado por várias empresas de RAG em produção. | Vendor menos estabelecido no mercado; exige avaliação própria antes de comprometer produção. |

**Atenção ao trocar embedding**: dimensão muda (BGE-m3 = 1024 → outras dims
diferentes) → obrigatório `python scripts/ingest_rag.py --recreate` (seção 6).

### Robustez além da troca de peça

Pontos que a troca de vector store/embedding **não** resolve sozinha, mas que
diferenciam "funciona" de "robusto" em produção:

- **Observabilidade**: hoje só há log textual de hit/miss do RAG. Vale expor
  como métrica (quantas vezes cai no `RAG_SCORE_FLOOR`, quantas vezes não
  injeta nada) para acompanhar se o corpus de referência está sendo usado.
- **Backup/versionamento do corpus**: os `.txt`/PDFs de origem devem viver em
  storage durável (S3/GCS), não apenas no disco do servidor.
- **Rate limit / retry na ingestão**: ao trocar para embedding via API
  (Gemini/OpenAI/Voyage), `ingest_rag.py` precisa de backoff — hoje assume
  embedding local instantâneo.
- **Recriação de coleção sem downtime**: `--recreate` hoje é destrutivo. Em
  produção, popular a coleção nova em paralelo (nome diferente) e só trocar
  `QDRANT_COLLECTION` depois de validar, evitando janela sem RAG.
