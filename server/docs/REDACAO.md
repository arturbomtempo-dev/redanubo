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
curl -X POST http://localhost:8000/essays \
  -F "transcription=A inteligência artificial representa um dos maiores avanços tecnológicos do século XXI." \
  -F "user_id=33333333-0000-0000-0000-000000000001" \
  -F "theme_id=22222222-0000-0000-0000-000000000001" \
  -F "photo=@/caminho/para/redacao.jpg"
```

**Curl de exemplo — sem foto:**

```bash
curl -X POST http://localhost:8000/essays \
  -F "transcription=A inteligência artificial representa um dos maiores avanços tecnológicos do século XXI." \
  -F "user_id=33333333-0000-0000-0000-000000000001" \
  -F "theme_id=22222222-0000-0000-0000-000000000001"
```

---

### GET `/essays` — Listar todas as redações

Retorna uma lista de todas as redações no sistema, ordenadas por data de envio (mais recentes primeiro).

**Curl de exemplo:**

```bash
curl http://localhost:8000/essays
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

### GET `/essays/{essay_id}` — Consultar redação

Retorna os dados completos de uma redação, incluindo o texto atual.

**Curl de exemplo:**

```bash
curl http://localhost:8000/essays/44444444-0000-0000-0000-000000000001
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
curl -X PATCH http://localhost:8000/essays/44444444-0000-0000-0000-000000000001/transcription \
  -H "Content-Type: application/json" \
  -d '{
    "transcription": "Texto corrigido pelo usuário com parágrafos preservados.\n\nSegundo parágrafo da redação aqui."
  }'
```

**Regra de negócio:** Se o status for `UNDER_REVIEW` ou `CORRECTED`, a API retorna `409 Conflict`.

---

### PATCH `/essays/{essay_id}/submit` — Submeter para correção

Bloqueia a edição e sinaliza ao pipeline de correção que o texto está pronto.
Muda status de `SUBMITTED` para `UNDER_REVIEW`.

Após esta chamada, o front-end deve chamar as rotas de correção passando o
`essay_id` ou o texto da redação como input.

**Curl de exemplo:**

```bash
curl -X PATCH http://localhost:8000/essays/44444444-0000-0000-0000-000000000001/submit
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

### GET `/essays/{essay_id}/correction-results` — Buscar notas armazenadas

Retorna as notas por competência que já foram salvas no banco para uma redação, sem re-executar os agentes de IA.

Esse endpoint é utilizado pelo front-end na tela de resultados: após confirmar que o resultado do tema foi liberado (via `GET /themes/{theme_id}/results-released`), o front-end busca as notas aqui em vez de chamar novamente os agentes.

Retorna **lista vazia** se a redação ainda não tiver sido corrigida.

**Curl de exemplo:**

```bash
curl http://localhost:8000/essays/44444444-0000-0000-0000-000000000001/correction-results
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

## O que falta implementar (próximos passos)

Quem pegar esta tarefa deve implementar o seguinte:

### 1. Integração com os agentes de competência via `essay_id`

Após o `POST /essays/{id}/submit`, o front-end chama as rotas de correção.
Hoje as rotas de correção (`/corrections/essay`, `/corrections/competency/c1..c5`)
recebem o texto diretamente no body. O próximo passo é:

- Adicionar suporte para receber `essay_id` nas rotas de correção **em vez de** (ou além de) `essay_text`.
- O serviço de correção busca o `essay.transcription` pelo `essay_id`, garante que o status é
  `UNDER_REVIEW` e passa esse texto para os agentes.
- Ao finalizar, atualizar o status do essay para `CORRECTED`.

Exemplo do contrato esperado (a ser implementado):

```json
POST /corrections/essay
{
  "essay_id": "44444444-0000-0000-0000-000000000001"
}
```

### 2. Endpoint GET `/essays?user_id={uuid}` — Listar redações por usuário

O `EssayService.get_essays_by_user(user_id)` e
`EssayRepository.get_all_by_user(user_id)` já estão implementados.
Falta apenas expor uma rota GET que receba `user_id` como query param e
retorne `list[EssayResponse]`.

### 3. Autenticação

Todas as rotas de `/essays` devem exigir JWT de autenticação quando o módulo
de auth estiver integrado ao front-end. O `user_id` deverá vir do token,
não do body.

### 4. Ligação completa do pipeline (diagrama alvo)

```
POST /transcription (imagem)
  └─→ Retorna transcribed_text
        └─→ POST /essays { transcription, user_id, theme_id, photo_url }
              └─→ Retorna essay_id
                    ├─→ (opcional) PATCH /essays/{id}/transcription
                    └─→ PATCH /essays/{id}/submit
                          └─→ Front-end chama agentes C1–C5 (rotas /corrections/competency/*)
                                └─→ Notas salvas em essay_corrections + competency_scores
                                    Aluno vê tela de sucesso (resultado oculto)
                                        └─→ Funcionário libera: PATCH /themes/{id}/release-results
                                              └─→ GET /themes/{id}/results-released → true
                                                    └─→ GET /essays/{id}/correction-results
                                                          └─→ Aluno vê as notas
```

> Para o fluxo de liberação completo, veja [docs/LIBERACAO.md](LIBERACAO.md).
