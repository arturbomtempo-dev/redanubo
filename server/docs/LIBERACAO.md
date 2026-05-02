# Liberação de Resultados (RF18)

## Visão geral

Este documento descreve o módulo responsável por **controlar quando os resultados das correções de redações ficam visíveis para os alunos**.

Por padrão, ao corrigir uma redação, as notas por competência são armazenadas no banco de dados mas **não são exibidas imediatamente**. Um funcionário precisa, de forma explícita, liberar os resultados de um tema para que os alunos daquele tema consigam ver as notas.

O fluxo completo é:

```
1. Aluno envia redação para correção (PATCH /essays/{id}/submit)
       │
       ▼
2. Backend publica mensagem na fila RabbitMQ (essay_corrections)
       │  → Worker processa a cascata de avaliação pelos agentes de IA (C1–C5)
       │  → Notas ficam armazenadas em essay_corrections + competency_scores
       │  → Status da redação muda para CORRECTED
       │  → essays.results_released_at permanece NULL (resultado ainda oculto)
       ▼
3. Funcionário acessa a tela "Liberação de Notas"
       │  → Só pode liberar quando TODAS as redações do tema estão CORRECTED
       │  → has_pending_release=true indica que existem redações ainda não liberadas
       │  PATCH /themes/{id}/release-results  (ou /themes/release-results/bulk)
       │  → Campo results_released_at é preenchido em cada redação CORRECTED
       │    que ainda não havia sido liberada (essay.results_released_at = now)
       │  → Campo results_released_at do tema também é atualizado (auditoria)
       ▼
4. Aluno acessa a tela de correção
       │  GET /essays/{essay_id}/results-released  → { "released": true }
       │  GET /essays/{essay_id}/correction-results → notas armazenadas
       ▼
5. Front-end exibe as notas por competência

─── Fluxo de nova submissão após liberação ───────────────────────────────────

6. Outro aluno envia redação DEPOIS da liberação anterior
       │  → essays.results_released_at = NULL novamente para essa nova redação
       ▼
7. Worker corrige → status CORRECTED, results_released_at ainda NULL
       ▼
8. Funcionário vê badge "Nova Liberação Pendente" (has_pending_release=true)
       │  → Alunos com liberação anterior continuam vendo suas notas
       │  → Novo aluno vê tela "Aguardando Liberação"
       ▼
9. Funcionário clica em "Reliberar"
       │  → Apenas as redações com results_released_at=NULL são liberadas
       │  → Aluno novo agora consegue ver as notas
```

## Por que esse modelo?

- Evita que alunos vejam notas antes que a turma toda tenha sido corrigida.
- Permite que o funcionário valide ou revise os resultados antes de publicar.
- Alunos que enviaram **depois** de uma liberação anterior não veem as notas automaticamente — exige nova aprovação explícita do funcionário.
- Alunos com liberação anterior **não perdem** acesso às notas enquanto aguardam a nova liberação.
- A granularidade é por **redação individual**: cada `essay.results_released_at` é carimbado independentemente.

---

## Alterações no banco de dados

### Migration: `b7e4f5a6c8d9`

Adiciona dois campos opcionais à tabela `themes`:

| Campo                 | Tipo                       | Descrição                                                     |
| --------------------- | -------------------------- | ------------------------------------------------------------- |
| `results_released_at` | `TIMESTAMP WITH TIME ZONE` | Data/hora da última liberação (fuso horário de Brasília, −3h) |
| `released_by_user_id` | `UUID` (FK → `users.id`)   | Funcionário que realizou a última liberação                   |

Ambos os campos são `nullable`. Servem para auditoria — o controle real de visibilidade está no nível da redação (abaixo).

### Migration: `c8d9e0f1a2b3`

Adiciona um campo à tabela `essays`:

| Campo                 | Tipo                       | Descrição                                                        |
| --------------------- | -------------------------- | ---------------------------------------------------------------- |
| `results_released_at` | `TIMESTAMP WITH TIME ZONE` | Data/hora em que esta redação específica teve resultado liberado |

Enquanto `results_released_at` for `NULL` nesta coluna, o resultado dessa redação está **oculto para o aluno**, independentemente do status do tema.

Para aplicar:

```bash
alembic upgrade head
```

---

## Endpoints

### GET `/themes/release-status` — Status de liberação por tema

> **Autenticação:** requer token de usuário com role `STAFF`.

Lista todos os temas que possuem ao menos uma redação já corrigida, com seu respectivo status de liberação. Usado pela tela de gerenciamento do funcionário.

**Resposta (200 OK):**

```json
[
  {
    "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "title": "Cibersegurança no Home Office",
    "reference_week": "2026-10-14",
    "results_released_at": null,
    "released_by_user_id": null,
    "all_corrected": true,
    "has_pending_release": true
  },
  {
    "id": "yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy",
    "title": "Comunicação Assertiva e Feedback",
    "reference_week": "2026-10-07",
    "results_released_at": "2026-10-10T14:32:00-03:00",
    "released_by_user_id": "zzzzzzzz-zzzz-zzzz-zzzz-zzzzzzzzzzzz",
    "all_corrected": true,
    "has_pending_release": false
  }
]
```

- `results_released_at: null` + `has_pending_release: true` → nunca liberado, aguardando primeira liberação.
- `results_released_at` preenchido + `has_pending_release: false` → totalmente liberado, sem novas submissões pendentes.
- `results_released_at` preenchido + `has_pending_release: true` → liberado anteriormente, mas há novas redações submetidas após a última liberação — botão "Reliberar" fica ativo no front-end.

---

### PATCH `/themes/{theme_id}/release-results` — Liberar resultado de um tema

> **Autenticação:** requer token de usuário com role `STAFF`.

Libera os resultados de um tema específico. Registra o horário e o funcionário responsável.

Somente as redações com status `CORRECTED` que ainda **não foram liberadas** (`results_released_at IS NULL`) são carimbadas. Isso permite executar o endpoint múltiplas vezes para o mesmo tema (novas submissões após uma liberação anterior).

- Retorna `409 Conflict` se nem todas as redações do tema estiverem com status `CORRECTED`.
- Retorna `409 Conflict` se todas as redações corretas já foram liberadas (nenhuma pendente).

**Resposta (200 OK):**

```json
{
  "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "title": "Cibersegurança no Home Office",
  "reference_week": "2026-10-14",
  "results_released_at": "2026-10-15T09:00:00-03:00",
  "released_by_user_id": "zzzzzzzz-zzzz-zzzz-zzzz-zzzzzzzzzzzz",
  "all_corrected": true,
  "has_pending_release": false
}
```

---

### PATCH `/themes/release-results/bulk` — Liberar múltiplos temas de uma vez

> **Autenticação:** requer token de usuário com role `STAFF`.

Libera os resultados de vários temas em uma única chamada. Temas cujas redações ainda não foram todas corrigidas **ou** que não têm redações pendentes de liberação são **ignorados silenciosamente** (sem erro); apenas os efetivamente liberados nesta chamada são retornados.

**Body (JSON):**

```json
{
  "theme_ids": [
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy"
  ]
}
```

**Resposta (200 OK):** lista dos temas efetivamente liberados nesta chamada (mesma estrutura do endpoint individual).

---

### GET `/essays/{essay_id}/results-released` — Verificar se o resultado desta redação foi liberado

> **Autenticação:** nenhuma.

Endpoint leve, utilizado pelo front-end do aluno antes de exibir as notas. Verifica `essay.results_released_at IS NOT NULL`.

**Resposta (200 OK):**

```json
{ "released": true }
```

ou

```json
{ "released": false }
```

> **Atenção:** este endpoint substituiu o antigo `GET /themes/{theme_id}/results-released` para o fluxo do aluno. O endpoint de tema continua existindo mas foi marcado como obsoleto internamente.

---

### GET `/essays/{essay_id}/correction-results` — Buscar notas armazenadas de uma redação

> **Autenticação:** nenhuma.

Retorna as notas por competência já salvas no banco para uma redação. Esse endpoint é chamado pelo front-end depois de confirmar que os resultados foram liberados, em vez de re-executar os agentes de IA.

- Retorna lista vazia se a redação ainda não tiver sido corrigida.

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

---

## Estrutura do código

### Camada de modelo

**`app/models/theme.py`**

Dois campos adicionados ao modelo `Theme` (auditoria da liberação):

```python
results_released_at = Column(DateTime(timezone=True), nullable=True)
released_by_user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
```

**`app/models/essay.py`**

Campo adicionado ao modelo `Essay` (controle real de visibilidade):

```python
results_released_at = Column(DateTime(timezone=True), nullable=True)
```

### Camada de schema

**`app/schemas/theme_schema.py`**

| Schema                       | Descrição                                                             |
| ---------------------------- | --------------------------------------------------------------------- |
| `ThemeResponse`              | Atualizado para incluir `results_released_at` e `released_by_user_id` |
| `ThemeReleaseStatusResponse` | Inclui `has_pending_release: bool` além dos campos de liberação       |
| `BulkReleaseRequest`         | Body para a rota de liberação em massa (`theme_ids: list[UUID]`)      |

**`app/schemas/essay_schema.py`**

`EssayResponse` foi atualizado para expor `results_released_at: datetime | None`.

### Camada de repositório

**`app/repositories/theme_repository.py`**

| Método                                            | Descrição                                                                                       |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `get_themes_with_corrected_essays()`              | Retorna temas com ao menos uma redação corrigida (JOIN em `essay_corrections`)                  |
| `all_submitted_essays_corrected(theme_id)`        | `True` se todas as redações enviadas estão com status `CORRECTED`                               |
| `has_unreleased_corrected_essays(theme_id)`       | `True` se há redações `CORRECTED` com `results_released_at IS NULL`                             |
| `release_corrected_essays(theme_id, released_at)` | Bulk UPDATE: carimba `results_released_at` nas redações ainda não liberadas; retorna a contagem |

### Camada de serviço

**`app/services/theme_service.py`**

| Método                                           | Descrição                                                                    |
| ------------------------------------------------ | ---------------------------------------------------------------------------- |
| `get_themes_release_status()`                    | Lista temas com correções; calcula `has_pending_release` por tema            |
| `release_results(theme_id, staff_user_id)`       | Libera redações pendentes; rejeita se correções incompletas ou sem pendentes |
| `bulk_release_results(theme_ids, staff_user_id)` | Libera múltiplos temas; ignora os sem pendentes ou com correções incompletas |
| `check_results_released(theme_id)`               | **Obsoleto** — mantido para compatibilidade; use o endpoint de essay         |

O horário de liberação usa o fuso horário de Brasília (`UTC-3`) explicitamente:

```python
SAO_PAULO_TZ = timezone(timedelta(hours=-3))
now = datetime.now(SAO_PAULO_TZ)
self.repository.release_corrected_essays(theme_id, now)
theme.results_released_at = now  # auditoria
```

**`app/services/essay_service.py`**

| Método                             | Descrição                                            |
| ---------------------------------- | ---------------------------------------------------- |
| `get_correction_results(essay_id)` | Busca `EssayCorrection` + `CompetencyScore` do banco |

Retorna lista de dicionários com `competency_code`, `title`, `score`, `comment` e `competency_score_id`. Os títulos das competências são resolvidos internamente:

```python
competency_titles = {
    'C1': 'Norma padrão da língua escrita',
    'C2': 'Compreensão da proposta',
    'C3': 'Projeto de texto',
    'C4': 'Coesão e mecanismos linguísticos',
    'C5': 'Proposta de intervenção',
}
```

### Camada de rota

**`app/api/routes/theme_routes.py`**

> **Atenção à ordem das rotas:** os endpoints de path literal (`/release-status`, `/release-results/bulk`) devem obrigatoriamente ser declarados **antes** das rotas com parâmetro dinâmico `/{theme_id}`. O FastAPI resolve rotas por ordem de declaração — colocar um path literal depois de `/{theme_id}` faz o framework interpretar o literal como um UUID e retornar 422.

Ordem correta no arquivo:

```
GET  /themes/release-status          ← literal, deve vir antes
PATCH /themes/release-results/bulk   ← literal, deve vir antes
GET  /themes/{theme_id}              ← dinâmico
PATCH /themes/{theme_id}/release-results
GET  /themes/{theme_id}/results-released
```

**`app/api/routes/essay_routes.py`**

Endpoints disponíveis para o fluxo de correção:

```
GET /essays/{essay_id}/correction-results   ← notas armazenadas
GET /essays/{essay_id}/results-released     ← verifica liberação da redação
```

---

## Regras de negócio

1. **Liberação exige todas as correções concluídas.** O funcionário só pode liberar um tema quando **todas** as redações submetidas (status `UNDER_REVIEW` ou `CORRECTED`) já tiverem sido processadas pelo worker e estejam com status `CORRECTED`. Se houver redações ainda na fila, a API retorna `409` e o botão fica desabilitado no front-end.

2. **Liberação pode ser repetida.** O mesmo tema pode ser liberado múltiplas vezes. A cada nova liberação, apenas as redações com `results_released_at IS NULL` (submetidas após a liberação anterior) são carimbadas. Redações já liberadas não são afetadas.

3. **Visibilidade é individual por redação.** O campo `essay.results_released_at` é o único determinante de se um aluno pode ver suas notas. O campo `theme.results_released_at` é mantido para auditoria, mas não é consultado pelo front-end do aluno.

4. **Submissão tardia exige nova liberação.** Se um aluno envia redação depois que o funcionário já liberou os resultados, esse aluno verá a tela "Aguardando Liberação" até que o funcionário execute uma nova liberação. Alunos que já tiveram notas liberadas continuam vendo normalmente durante essa espera.

5. **Liberação em massa ignora sem pendências ou com correções incompletas.** No bulk, temas cujas redações não estão todas corrigidas ou que não possuem nenhuma redação pendente de liberação são silenciosamente pulados. O `409` só é retornado na rota individual.

6. **Temas sem correções não aparecem.** A rota `GET /themes/release-status` retorna apenas temas que têm ao menos uma redação com correção registrada em `essay_corrections`. Temas recém-criados ou sem redações enviadas não são listados.

7. **Campo `all_corrected` e `has_pending_release` na resposta.** O `ThemeReleaseStatusResponse` inclui dois campos booleanos:
   - `all_corrected`: todas as redações enviadas foram processadas pelo worker.
   - `has_pending_release`: existem redações corrigidas que ainda não foram liberadas.
     O front-end usa ambos para decidir o estado do badge e a disponibilidade do botão de liberação:

   | Estado do badge                   | Condição                                                       |
   | --------------------------------- | -------------------------------------------------------------- |
   | Correção em Andamento (azul)      | `!all_corrected`                                               |
   | Aguardando Liberação (amarelo)    | `all_corrected && !results_released_at && has_pending_release` |
   | Nova Liberação Pendente (laranja) | `all_corrected && results_released_at && has_pending_release`  |
   | Liberado (verde)                  | `results_released_at && !has_pending_release`                  |

8. **Verificação de liberação é pública.** A rota `GET /themes/{id}/results-released` não exige autenticação, pois o front-end do aluno precisa chamá-la sem token de acesso especial.
