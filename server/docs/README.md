# RedaNubo API (FastAPI)

API backend do projeto RedaNubo, construída com FastAPI e arquitetura em camadas.

Este README é o guia principal para qualquer pessoa que acabou de clonar o repositório e quer rodar tudo localmente do zero, além de servir como referência para entender a estrutura, padrões e boas práticas do projeto.

---

## Visão geral e estrutura do projeto

O RedaNubo segue uma **arquitetura em camadas**, separando responsabilidades para facilitar manutenção, testes e evolução. Cada camada tem um papel claro:

- **`app/api/routes`**: define as rotas HTTP, contratos de entrada/saída e status codes.
- **`app/services`**: implementa as regras de negócio e orquestra os casos de uso.
- **`app/repositories`**: faz o acesso a dados usando SQLAlchemy.
- **`app/schemas`**: define os contratos de request/response (Pydantic).
- **`app/models`**: entidades do banco de dados.
- **`app/adapters`**: integrações externas e agentes de IA (Gemini, agentes de competência, transcrição).
- **`app/handlers`**: tratamento centralizado de exceções.
- **`app/exceptions`**: exceções de domínio da aplicação.
- **`app/core`**: configurações e componentes de infraestrutura compartilhados.
- **`app/utils`**: funções utilitárias reutilizáveis.

Esse padrão reduz acoplamento, facilita testes e permite evoluir módulos sem quebrar a API pública.

---

## Funcionalidades já implementadas

### Cadastro de usuários

- CRUD completo em `/users`.
- Validações de dados (email, CPF, telefone, senha etc.).
- Upload de imagem de perfil (Cloudinary).
- Toda a lógica separada por camadas.

### Autenticação (JWT)

- Login em `/users/login` com email e senha.
- Refresh de token em `/users/refresh` com `refresh_token` no body.
- Retorno de `access_token` e `refresh_token` no login.
- Validação de tipo de token e `jti` no fluxo de refresh.

### Correção de redação (arquitetura multi-agente + RabbitMQ)

- Arquitetura com **6 agentes no fluxo**: 5 agentes de competência ENEM (C1-C5) + 1 agente auditor final (C6, LLM-as-a-Judge).
- Correção **assíncrona via RabbitMQ**: ao submeter uma redação (`PATCH /essays/{id}/submit`), uma mensagem é publicada na fila `essay_corrections`. O **worker** (`python -m app.worker`) consome a fila e executa a cascata de correção em segundo plano.
- Fluxo em **cascata com prioridade C2**: C2 → C1 → C3 → C4 → C5 → C6 (Judge). Se C2 atribui nota 0, todas as demais recebem 0 (anulação).
- Rotas individuais por competência continuam disponíveis: `/corrections/competency/c1` até `/c5`.
- Rota de correção completa (cascata): `/corrections/competency/full`.
- Rota geral com Gemini + cascata: `/corrections/essay`.

> **Importante:** o frontend **não** chama mais os agentes de IA diretamente. O fluxo é: submit → fila RabbitMQ → worker processa → funcionário libera → aluno vê resultado.

### Transcrição de imagem (Gemini Vision)

- Rota: `/transcription`
- Recebe imagem do formulário (JPEG, PNG, WebP, BMP, TIFF)
- Usa **Gemini Vision** para transcrever caligrafia manuscrita e texto impresso direto
- Retorna texto completo transcrito com parágrafos preservados
- **Requer**: `GEMINI_API_KEY` configurada no `.env`

> Mais detalhes em [docs/TRANSCRICAO.md](TRANSCRICAO.md).

### Temas e Eixos

- CRUD completo de eixos temáticos em `/axes`.
- CRUD completo de temas em `/themes`, com suporte a vínculos de eixos e textos motivadores.
- Validações de existência: ao criar um tema, todos os `axis_ids` e `user_id` são verificados.

| Método   | Rota           | Descrição                                          |
| -------- | -------------- | -------------------------------------------------- |
| `POST`   | `/axes`        | Cria um eixo temático                              |
| `GET`    | `/axes`        | Lista todos os eixos                               |
| `GET`    | `/axes/{id}`   | Consulta eixo por UUID                             |
| `PATCH`  | `/axes/{id}`   | Atualiza título do eixo                            |
| `DELETE` | `/axes/{id}`   | Remove eixo por UUID                               |
| `POST`   | `/themes`      | Cria tema com eixos e textos motivadores opcionais |
| `GET`    | `/themes`      | Lista todos os temas (mais recentes primeiro)      |
| `GET`    | `/themes/{id}` | Consulta tema com eixos e textos motivadores       |
| `PATCH`  | `/themes/{id}` | Atualiza campos escalares do tema                  |
| `DELETE` | `/themes/{id}` | Remove tema, eixos vinculados e textos motivadores |

### Liberação de resultados de correção (RF18)

- Controla quando as notas ficam visíveis para os alunos após a correção.
- A liberação é feita por tema: um funcionário libera e todos os alunos daquele tema passam a ver as notas.
- **Pré-requisito**: só é possível liberar quando **todas** as redações submetidas do tema já foram corrigidas pelo worker (status `CORRECTED`). Enquanto houver redações na fila, o botão de liberação fica desabilitado.
- Suporta liberação individual e em massa (em massa ignora temas com correções pendentes).

| Método  | Rota                              | Auth  | Descrição                                            |
| ------- | --------------------------------- | ----- | ---------------------------------------------------- |
| `GET`   | `/themes/release-status`          | STAFF | Lista temas com correções e seus status de liberação |
| `PATCH` | `/themes/{id}/release-results`    | STAFF | Libera resultado de um tema                          |
| `PATCH` | `/themes/release-results/bulk`    | STAFF | Libera resultados de múltiplos temas de uma vez      |
| `GET`   | `/themes/{id}/results-released`   | —     | Verifica se resultados de um tema estão liberados    |
| `GET`   | `/essays/{id}/correction-results` | —     | Retorna as notas armazenadas de uma redação          |

> Mais detalhes em [docs/LIBERACAO.md](LIBERACAO.md).

### Notificações por e-mail (RF10)

- Quando o funcionário libera os resultados de um tema, todos os alunos que enviaram redações para aquele tema recebem um e-mail automático.
- O e-mail contém o nome do tema, a data de envio e um link direto para a página de resultados.
- **Sem duplicatas**: o sistema marca cada redação notificada (`email_notified_at`). Em re-liberações, apenas alunos com novas redações recebem o e-mail.
- Usa Gmail App Password via SMTP/TLS. **Cada desenvolvedor deve configurar** suas credenciais no `.env`.
- Templates HTML em Handlebars, padronizados com a identidade visual do RedaNubo.

> Mais detalhes e instruções de configuração em [docs/NOTIFICACOES.md](NOTIFICACOES.md).

### Gerenciamento de redações (pipeline de salvamento e envio)

- Rota base: `/essays`
- Persiste o texto transcrito no banco para o usuário revisar e editar antes de enviar para correção.
- Valida existência de `user_id` e `theme_id` ao salvar.
- Fluxo completo: **salvar** → **editar** (opcional) → **submeter para correção**

Endpoints disponíveis:

| Método  | Rota                         | Descrição                                         |
| ------- | ---------------------------- | ------------------------------------------------- |
| `POST`  | `/essays`                    | Salva texto transcrito. Retorna UUID da redação.  |
| `GET`   | `/essays`                    | Lista todas as redações (mais recentes primeiro). |
| `GET`   | `/essays/{id}`               | Consulta redação salva.                           |
| `PATCH` | `/essays/{id}/transcription` | Atualiza texto (usuário corrige OCR).             |
| `PATCH` | `/essays/{id}/submit`        | Submete para correção (publica na fila RabbitMQ). |

> Mais detalhes e exemplos de uso em [docs/REDACAO.md](REDACAO.md).

---

## Stack utilizada

- Python 3.12+
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL (via Docker)
- RabbitMQ (via Docker) — fila de mensageria para correção assíncrona
- Ruff (lint/format)

---

## Como rodar o projeto do zero

> **⚠️ Atenção: o projeto requer dois terminais rodando simultaneamente.**
>
> - **Terminal 1** — API: `uvicorn app.main:app --reload`
> - **Terminal 2** — Worker de correções: `python -m app.worker`
>
> Sem o worker rodando, as redações enviadas ficam presas na fila do RabbitMQ e nunca são corrigidas. O funcionário não verá o botão de liberação e o aluno nunca receberá o resultado.

**Pré-requisitos:**

- Python 3.12+ instalado
- Docker Desktop (ou Docker Engine + Compose)

**Passo a passo:**

1. Clone o repositório e acesse a pasta `server`.
2. Crie o ambiente virtual:
   ```bash
   python3 -m venv venv
   ```
3. Ative o ambiente virtual:
   - Linux/macOS: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`
4. Atualize o pip:
   ```bash
   python -m pip install --upgrade pip
   ```
5. Instale as dependências principais:
   ```bash
   python -m pip install -r requirements.txt
   ```
6. Instale as dependências de desenvolvimento:
   ```bash
   python -m pip install -r requirements-dev.txt
   ```
7. Copie o arquivo de variáveis de ambiente:

   ```bash
   cp .env.example .env
   ```

   Ajuste os valores no `.env` conforme necessário.
   Para autenticação JWT, configure também:
   - `ALGORITHM` (padrão: `HS256`)
   - `ACCESS_TOKEN_EXPIRE_MINUTES` (padrão: `30`)

   Para liberar o front local, configure `CORS_ALLOWED_ORIGINS` com a origem do frontend
   (ex.: `http://localhost:3000`).

8. Suba o banco PostgreSQL e o RabbitMQ com Docker:

   ```bash
   docker compose up -d
   ```

   Isso inicia dois containers:
   - **postgres-reda-nubo** — banco de dados PostgreSQL na porta 5434
   - **rabbitmq-reda-nubo** — broker de mensagens RabbitMQ na porta 5673 (AMQP) e 15673 (painel web)

   O painel de gerenciamento do RabbitMQ fica em [http://localhost:15673](http://localhost:15673) (usuário/senha padrão: `guest`/`guest`).

9. Rode as migrações:
   ```bash
   alembic upgrade head
   ```
10. Inicie a API:
    ```bash
    uvicorn app.main:app --reload
    ```
11. Em **outro terminal**, inicie o worker de correções:
    ```bash
    python -m app.worker
    ```
    O worker consome mensagens da fila `essay_corrections` e processa as redações
    chamando os agentes de IA (C1–C5) + auditoria final C6 de forma assíncrona. Sem ele rodando, as
    redações ficam na fila aguardando processamento.

---

## Documentação da API

Com a API rodando, acesse:

- Swagger UI: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs) (documentação interativa gerada automaticamente)
- OpenAPI JSON: [http://127.0.0.1:8001/openapi.json](http://127.0.0.1:8001/openapi.json)
- Health/root: [http://127.0.0.1:8001/](http://127.0.0.1:8001/)

---

## Boas práticas do projeto

- **Arquitetura em camadas:** mantenha a separação de responsabilidades.
- **Tratamento de erros:** sempre centralizado (handlers/exceptions).
- **Comentários:**
  - Não use comentários de linha redundantes com `#`.
  - Prefira docstrings e nomes claros.
  - Use comentários de bloco apenas quando realmente necessário para explicar regras ou trechos complexos.
- **Nomenclatura:**
  - Use `snake_case` para arquivos, funções e variáveis.
  - Classes em `CamelCase`.
- **Formatação:**
  - Sempre utilize o Ruff para garantir a formatação e lint do código.
- **Documentação:**
  - Não crie novos arquivos Markdown sem necessidade. Atualize os existentes (`README.md`, `FORMATACAO.md`, `CORRECAO.md`, `INSTRUCOES.md`).

Mais detalhes e padrões estão em [INSTRUCOES.md](INSTRUCOES.md).

---

## Documentação complementar

- **Formatação e lint:** [docs/FORMATACAO.md](docs/FORMATACAO.md)
- **Correção de redação (IA):** [docs/CORRECAO.md](docs/CORRECAO.md)
- **Gerenciamento de redações:** [docs/REDACAO.md](docs/REDACAO.md)
- **Liberação de resultados (RF18):** [docs/LIBERACAO.md](docs/LIBERACAO.md)
- **Notificações por e-mail (RF10):** [docs/NOTIFICACOES.md](docs/NOTIFICACOES.md)
- **Transcrição de imagem:** [docs/TRANSCRICAO.md](docs/TRANSCRICAO.md)
- **Instruções e padrões de implementação:** [INSTRUCOES.md](INSTRUCOES.md)

---

## Solução rápida de problemas

### Erro de conexão com banco

- Confirme que o Docker está rodando: `docker compose up -d`
- Confira variáveis `DB_*` no `.env`
- Rode novamente `alembic upgrade head`

### Erro na integração com Gemini

- Valide `GEMINI_API_KEY` e `GEMINI_MODEL` no `.env`
- Verifique limites/quota da chave
- Teste novamente pelo endpoint `/corrections/essay`
- **Para testar sem gastar tokens:** mantenha `USE_MOCK_FALLBACK=true` no `.env` (padrão). O sistema retorna dados mockados quando a API falha. Veja detalhes em [docs/CORRECAO.md](docs/CORRECAO.md).

### Redações não estão sendo corrigidas

- Verifique se o container do RabbitMQ está rodando: `docker compose up -d`
- Verifique se o worker está rodando em um terminal separado: `python -m app.worker`
- Confira as variáveis `RABBITMQ_*` no `.env` (se customizou usuário/senha)
- Acesse o painel do RabbitMQ em http://localhost:15673 para inspecionar a fila

---

## Dúvidas?

Consulte a rota `/docs` para documentação automática dos endpoints.

Para padrões, exemplos e diretrizes de implementação, consulte sempre o [INSTRUCOES.md](INSTRUCOES.md).

## Pré-requisitos

Instale na máquina:

- Python 3.12+
- Docker Desktop (ou Docker Engine + Compose)

## Setup local (passo a passo, do zero)

No diretório `server`:

1. Criar ambiente virtual

```bash
python3 -m venv venv
```

2. Ativar ambiente virtual

```bash
source venv/bin/activate
```

3. Atualizar `pip`

```bash
python -m pip install --upgrade pip
```

4. Instalar dependências de runtime

```bash
python -m pip install -r requirements.txt
```

5. Instalar dependências de desenvolvimento

```bash
python -m pip install -r requirements-dev.txt
```

6. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Depois, ajuste os valores no arquivo `.env`.

7. Subir o banco PostgreSQL com Docker

```bash
docker compose up -d
```

8. Rodar migrações

```bash
alembic upgrade head
```

9. Iniciar a API

```bash
uvicorn app.main:app --reload
```

## Como acessar a documentação da API

Com a API em execução:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Health/root: `http://127.0.0.1:8000/`

## Fluxo de desenvolvimento recomendado

1. Ative o ambiente virtual
2. Garanta que o Docker (Postgres) está rodando
3. Rode a API com `uvicorn`
4. Teste endpoints pelo `/docs`
5. Formate/linte antes de subir alterações

## Boas práticas do projeto

- manter código em camadas (evitar lógica de negócio em rotas)
- tratar erros de forma centralizada (handlers/exceptions)
- não usar comentários redundantes com `#` para descrever o óbvio
- preferir docstrings e nomes claros em funções/classes
- criar comentários somente quando forem realmente necessários para contexto de bloco/regra
- manter consistência com Ruff e padrões definidos no projeto

## Documentação complementar

- Formatação e lint: [docs/FORMATACAO.md](docs/FORMATACAO.md)
- Correção de redação (IA): [docs/CORRECAO.md](docs/CORRECAO.md)
- Notificações por e-mail (RF10): [docs/NOTIFICACOES.md](docs/NOTIFICACOES.md)

## Solução rápida de problemas

### Erro de conexão com banco

- confirme `docker compose up -d`
- confira variáveis `DB_*` no `.env`
- rode novamente `alembic upgrade head`

### Erro na integração com Gemini

- valide `GEMINI_API_KEY` e `GEMINI_MODEL` no `.env`
- verifique limites/quota do projeto da chave
- teste novamente pelo endpoint `/corrections/essay`
