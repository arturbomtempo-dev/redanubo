# Gerenciamento de Redações (Essays)

## Visão geral

Este documento descreve o módulo responsável por **salvar, editar, submeter e exibir resultados** de uma redação.

O fluxo completo é:

```
1. POST /transcription                  → Gemini Vision lê a imagem e retorna o texto
       │
       ▼
2. POST /essays                         → Front-end salva o texto transcrito no banco
       │                                  (status: SUBMITTED)
       ▼
3. (opcional) PATCH /essays/{id}/transcription
       │                                → Usuário corrige erros do OCR no front-end
       │                                  e envia o texto revisado
       ▼
4. PATCH /essays/{id}/submit            → Usuário confirma o texto e submete
       │                                  (status: UNDER_REVIEW, texto fica bloqueado)
       ▼
5. POST /corrections/competency/c2      → Front-end dispara a cascata de agentes (C1–C5)
   POST /corrections/competency/c1...      As notas são salvas em essay_corrections
       │                                  e competency_scores. O resultado ainda
       │                                  não é exibido ao aluno.
       ▼
6. Funcionário libera o resultado       → PATCH /themes/{theme_id}/release-results
       │                                  (ver docs/LIBERACAO.md)
       ▼
7. Aluno acessa a tela de resultados
       │
       ├─ GET /themes/{theme_id}/results-released  → { "released": true }
       │
       └─ GET /essays/{id}/correction-results      → Notas armazenadas no banco
```

> **Atenção:** a partir do RF18, os resultados das correções **não são exibidos imediatamente** ao aluno. O front-end executa a correção em segundo plano durante o envio e exibe os resultados apenas após a liberação pelo funcionário responsável. Veja [docs/LIBERACAO.md](LIBERACAO.md) para o fluxo completo de liberação.

## Por que salvar no banco antes de corrigir?

O texto transcrito é grande (até centenas de linhas), contém parágrafos, quebras de linha,
acentos e caracteres especiais. Salvar no banco via campo `TEXT` (PostgreSQL, sem limite de tamanho)
resolve três problemas:

1. O texto fica disponível para o front-end exibir e o usuário editar sem perder o conteúdo.
2. O status da redação rastreia em qual etapa do pipeline ela está.
3. O `essay_id` é a chave de ligação com as correções e notas por competência.

## Modelo de dados

| Campo           | Tipo         | Descrição                                                       |
| --------------- | ------------ | --------------------------------------------------------------- |
| `id`            | UUID         | Identificador único da redação                                  |
| `user_id`       | UUID (FK)    | Aluno dono da redação (opcional, até autenticação estar pronta) |
| `theme_id`      | UUID (FK)    | Tema da semana vinculado (opcional)                             |
| `photo_url`     | VARCHAR(500) | URL da imagem original no Cloudinary (opcional)                 |
| `transcription` | TEXT         | Texto completo da redação, parágrafos e caracteres preservados  |
| `status`        | ENUM         | `SUBMITTED` → `UNDER_REVIEW` → `CORRECTED`                      |
| `submitted_at`  | TIMESTAMP    | Data/hora em que a redação foi criada                           |

### Status

| Status         | Significado                                                              |
| -------------- | ------------------------------------------------------------------------ |
| `SUBMITTED`    | Texto salvo, aguardando revisão ou envio para correção                   |
| `UNDER_REVIEW` | Enviado para correção; texto **bloqueado** para edição                   |
| `CORRECTED`    | Agentes concluíram a avaliação; notas disponíveis em `essay_corrections` |

## Endpoints

### POST `/essays` — Salvar texto transcrito

Cria uma nova redação com o texto retornado por `/transcription`.

**Content-Type:** `multipart/form-data`

**Campos do formulário:**

| Campo           | Tipo   | Obrigatório | Descrição                                   |
| --------------- | ------ | ----------- | ------------------------------------------- |
| `transcription` | string | ✅          | Texto completo transcrito (mínimo 10 chars) |
| `user_id`       | UUID   | —           | UUID do aluno dono da redação               |
| `theme_id`      | UUID   | —           | UUID do tema da semana                      |
| `photo`         | file   | —           | Imagem original da redação (upload direto)  |

Se `photo` for enviado, a imagem é carregada no Cloudinary e a URL resultante é armazenada em `photo_url`.

**Resposta (201 Created):**

```json
{
  "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "user_id": "33333333-0000-0000-0000-000000000001",
  "theme_id": "22222222-0000-0000-0000-000000000001",
  "photo_url": "https://res.cloudinary.com/...",
  "transcription": "A inteligência artificial representa um dos maiores avanços...\n\nNo contexto brasileiro, entretanto, observa-se que...",
  "status": "SUBMITTED",
  "submitted_at": "2026-03-25T21:00:00.000Z"
}
```

**Curl de exemplo — com upload de foto:**

```bash
curl -X POST http://localhost:8001/essays \
  -F "transcription=A inteligência artificial representa um dos maiores avanços tecnológicos do século XXI." \
  -F "user_id=33333333-0000-0000-0000-000000000001" \
  -F "theme_id=22222222-0000-0000-0000-000000000001" \
  -F "photo=@/caminho/para/redacao.jpg"
```

**Curl de exemplo — sem foto:**

```bash
curl -X POST http://localhost:8001/essays \
  -F "transcription=A inteligência artificial representa um dos maiores avanços tecnológicos do século XXI." \
  -F "user_id=33333333-0000-0000-0000-000000000001" \
  -F "theme_id=22222222-0000-0000-0000-000000000001"
```

---

### POST `/essays/draft` — Criar rascunho sem transcrição

Usado quando a transcrição automática (OCR/Gemini Vision) falha e o aluno precisa digitar o texto manualmente na tela de revisão. A foto ainda é enviada ao Cloudinary (se houver), para o aluno poder consultá-la enquanto digita.

**Content-Type:** `multipart/form-data`

**Campos do formulário:** os mesmos de `POST /essays`, exceto que `transcription` não é aceito aqui (o rascunho começa sem texto).

**Curl de exemplo:**

```bash
curl -X POST http://localhost:8001/essays/draft \
  -F "user_id=33333333-0000-0000-0000-000000000001" \
  -F "theme_id=22222222-0000-0000-0000-000000000001" \
  -F "photo=@/caminho/para/redacao.jpg"
```

---

### GET `/essays` — Listar todas as redações

Retorna uma lista de todas as redações no sistema, ordenadas por data de envio (mais recentes primeiro).

**Curl de exemplo:**

```bash
curl http://localhost:8001/essays
```

**Resposta (200 OK):**

```json
[
  {
    "id": "44444444-0000-0000-0000-000000000001",
    "user_id": "33333333-0000-0000-0000-000000000001",
    "theme_id": "22222222-0000-0000-0000-000000000001",
    "photo_url": "https://res.cloudinary.com/...",
    "transcription": "A inteligência artificial...",
    "status": "UNDER_REVIEW",
    "submitted_at": "2026-03-25T21:10:00.000Z"
  },
  {
    "id": "55555555-0000-0000-0000-000000000002",
    "user_id": "33333333-0000-0000-0000-000000000001",
    "theme_id": "22222222-0000-0000-0000-000000000001",
    "photo_url": "https://res.cloudinary.com/...",
    "transcription": "O desenvolvimento sustentável...",
    "status": "SUBMITTED",
    "submitted_at": "2026-03-25T20:00:00.000Z"
  }
]
```

---

### GET `/essays/user/{user_id}` — Listar redações de um aluno

Retorna as redações de um aluno específico, com o título do tema já resolvido. Usado pela tela "Minhas Notas" do aluno.

**Curl de exemplo:**

```bash
curl http://localhost:8001/essays/user/33333333-0000-0000-0000-000000000001
```

---

### GET `/essays/user/{user_id}/dashboard` — Estatísticas do aluno

Retorna estatísticas agregadas para os gráficos de desempenho do aluno. Considera **apenas** redações já liberadas (`results_released_at` preenchido), para não expor notas ainda não divulgadas pelo funcionário.

**Curl de exemplo:**

```bash
curl http://localhost:8001/essays/user/33333333-0000-0000-0000-000000000001/dashboard
```

**Resposta (200 OK):**

```json
{
  "total_released": 3,
  "average_score": 780.0,
  "best_score": 880,
  "essays_over_time": [
    { "submitted_at": "2026-03-10", "total_score": 680 },
    { "submitted_at": "2026-03-20", "total_score": 780 },
    { "submitted_at": "2026-04-01", "total_score": 880 }
  ],
  "competency_averages": {
    "C1": 150,
    "C2": 170,
    "C3": 160,
    "C4": 155,
    "C5": 165
  }
}
```

---

### GET `/essays/{essay_id}` — Consultar redação

Retorna os dados completos de uma redação, incluindo o texto atual.

**Curl de exemplo:**

```bash
curl http://localhost:8001/essays/44444444-0000-0000-0000-000000000001
```

---

### PATCH `/essays/{essay_id}/transcription` — Editar texto

Atualiza o texto da redação após revisão do usuário. Só funciona com status `SUBMITTED`.
Se o usuário perceber que o OCR errou alguma palavra, parágrafo ou acentuação,
ele corrige no front-end e envia o texto atualizado aqui.

**Request body (JSON):**

```json
{
  "transcription": "A inteligência artificial representa um dos maiores avanços tecnológicos do século XXI.\n\nNo contexto brasileiro, todavia, observa-se que ainda existe uma grande desigualdade no acesso a essas tecnologias, o que reforça disparidades históricas."
}
```

**Curl de exemplo:**

```bash
curl -X PATCH http://localhost:8001/essays/44444444-0000-0000-0000-000000000001/transcription \
  -H "Content-Type: application/json" \
  -d '{
    "transcription": "Texto corrigido pelo usuário com parágrafos preservados.\n\nSegundo parágrafo da redação aqui."
  }'
```

**Regra de negócio:** Se o status for `UNDER_REVIEW` ou `CORRECTED`, a API retorna `409 Conflict`.

---

### PATCH `/essays/{essay_id}/submit` — Submeter para correção

Bloqueia a edição e sinaliza ao pipeline de correção que o texto está pronto.
Muda status de `SUBMITTED` para `UNDER_REVIEW` e **publica a mensagem de correção na fila RabbitMQ** (`publish_correction_task`). O front-end não chama mais os agentes de IA diretamente — o worker consome a mensagem e executa a cascata completa (C2→C1→C3→C4→C5→C6) em segundo plano.

**Curl de exemplo:**

```bash
curl -X PATCH http://localhost:8001/essays/44444444-0000-0000-0000-000000000001/submit
```

**Resposta (200 OK):**

```json
{
  "id": "44444444-0000-0000-0000-000000000001",
  "status": "UNDER_REVIEW",
  ...
}
```

---

### POST `/essays/{essay_id}/requeue` — Reenfileirar correção (STAFF)

> **Autenticação:** requer token de usuário com role `STAFF`.

Reenfileira manualmente uma redação que ficou travada em `UNDER_REVIEW` porque a mensagem original foi descartada do RabbitMQ após esgotar as tentativas de reprocessamento (`MAX_RETRIES` no worker). Não altera o status da redação — apenas publica uma nova mensagem de correção na fila.

- Retorna `409 Conflict` se a redação já estiver `CORRECTED` (nada a fazer).
- Retorna `409 Conflict` se a redação ainda estiver `SUBMITTED` (nunca foi submetida para correção).

**Curl de exemplo:**

```bash
curl -X POST http://localhost:8001/essays/44444444-0000-0000-0000-000000000001/requeue \
  -H "Authorization: Bearer <token_de_funcionario>"
```

**Resposta (200 OK):**

```json
{ "queued": true, "essay_id": "44444444-0000-0000-0000-000000000001" }
```

---

### GET `/essays/{essay_id}/correction-results` — Buscar notas armazenadas

Retorna as notas por competência que já foram salvas no banco para uma redação, sem re-executar os agentes de IA.

Esse endpoint é utilizado pelo front-end na tela de resultados: após confirmar que o resultado do tema foi liberado (via `GET /themes/{theme_id}/results-released`), o front-end busca as notas aqui em vez de chamar novamente os agentes.

Retorna **lista vazia** se a redação ainda não tiver sido corrigida.

**Curl de exemplo:**

```bash
curl http://localhost:8001/essays/44444444-0000-0000-0000-000000000001/correction-results
```

**Resposta (200 OK):**

```json
[
  {
    "competency_code": "C1",
    "title": "Norma padrão da língua escrita",
    "score": 160,
    "comment": "O texto apresenta domínio satisfatório da norma culta...",
    "competency_score_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
  },
  {
    "competency_code": "C2",
    "title": "Compreensão da proposta",
    "score": 120,
    "comment": "O tema foi abordado de forma parcial...",
    "competency_score_id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
  }
]
```

> Para entender quando esse endpoint deve ser chamado em relação à liberação do resultado, veja [docs/LIBERACAO.md](LIBERACAO.md).

---

## Códigos de erro

| Status HTTP | Situação                                                   |
| ----------- | ---------------------------------------------------------- |
| `404`       | Essay não encontrada                                       |
| `409`       | Tentativa de editar/submeter um essay já em `UNDER_REVIEW` |
| `422`       | Tentativa de submeter essay sem texto de transcrição       |

---

## Limitações conhecidas

O pipeline descrito acima já está completo e em produção. O único ponto em aberto é:

### Autenticação nas rotas de `/essays`

A maioria das rotas de `/essays` ainda não exige um token JWT (o `user_id` é recebido diretamente no corpo/parâmetro da requisição, e não extraído do token). A exceção é `POST /essays/{id}/requeue`, que já exige role `STAFF`. Se o front-end passar a autenticar 100% dos fluxos de aluno, o ideal é que as demais rotas também passem a exigir JWT e obtenham o `user_id` do token em vez de confiar no valor enviado pelo cliente.

## Pipeline completo (diagrama)

```
POST /transcription (imagem)
  └─→ Retorna transcribed_text
        └─→ POST /essays { transcription, user_id, theme_id, photo_url }
              └─→ Retorna essay_id
                    ├─→ (opcional) PATCH /essays/{id}/transcription
                    └─→ PATCH /essays/{id}/submit
                          └─→ Backend publica mensagem na fila RabbitMQ (essay_corrections)
                                └─→ Worker (python -m app.worker) consome a fila
                                      └─→ Executa a cascata C2→C1→C3→C4→C5→C6 (Judge)
                                            └─→ Notas salvas em essay_corrections + competency_scores
                                                Aluno vê tela de sucesso (resultado ainda oculto)
                                                    └─→ Funcionário libera: PATCH /themes/{id}/release-results
                                                          └─→ GET /essays/{id}/results-released → true
                                                                └─→ GET /essays/{id}/correction-results
                                                                      └─→ Aluno vê as notas
```

> Para o fluxo de liberação completo, veja [docs/LIBERACAO.md](LIBERACAO.md). Para a arquitetura da correção multiagente e do worker, veja [docs/CORRECAO.md](CORRECAO.md).
