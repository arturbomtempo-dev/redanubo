# 🚀 Guia Rápido de Startup - RedaNubo Backend

## ⚡ (Versão Super Rápida)

Se já tem tudo instalado:

```bash
# Terminal 1 - Suba os containers
docker compose up -d

# Terminal 1 - Rode as migrations (se primeira vez)
alembic upgrade head

# Terminal 1 - Suba o backend
uvicorn app.main:app --reload --port 8001

# Terminal 2 - Suba o worker (em outro terminal)
python -m app.worker
```

Depois acesse:

- **API Docs**: http://localhost:8001/docs
- **RabbitMQ Dashboard**: http://localhost:15673 (guest/guest)

---

## 📋 Pré-requisitos (Instalação Uma Única Vez)

Você precisa ter instalado na sua máquina:

- **Python 3.12+** — [Download](https://www.python.org/downloads/)
- **Docker Desktop** — [Download](https://www.docker.com/products/docker-desktop)
- **Git** — [Download](https://git-scm.com/download)

Verifique se está tudo OK:

```bash
python --version          # Deve ser 3.12+
docker --version          # Qualquer versão recente
docker compose --version  # Deve estar instalado
```

---

## 🔧 Setup Inicial (Primeira Vez Apenas)

Faça uma única vez quando clonar o projeto:

### 1️⃣ Criar o ambiente virtual

```bash
cd /Users/artur/Desktop/plf-es-2026-1-ti4-1247100-redanubo/Codigo/server
python3 -m venv venv
```

### 2️⃣ Ativar o ambiente virtual

**macOS/Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

Você deve ver `(venv)` no inicio do seu prompt.

### 3️⃣ Atualizar pip

```bash
python -m pip install --upgrade pip
```

### 4️⃣ Instalar dependências

```bash
# Dependências principais
pip install -r requirements.txt

# Dependências de desenvolvimento (lint, format, etc)
pip install -r requirements-dev.txt
```

### 5️⃣ Copiar arquivo de configuração

```bash
# O arquivo .env já existe, mas se precisar resetar:
cp .env.example .env
```

✅ **Setup inicial completo!** Agora você pode rodar o servidor quantas vezes quiser.

---

## 🎯 Rodar o Backend (Todos os Dias)

### Pré-voos (sempre que reinicia o PC)

```bash
# 1. Ativar o venv
source venv/bin/activate  # macOS/Linux
# ou
venv\Scripts\activate      # Windows
```

### Terminal 1️⃣ — Suba os containers (Docker)

```bash
docker compose up -d
```

**Saída esperada:**

```
[+] Running 2/2
 ✔ Container postgres-reda-nubo   Started
 ✔ Container rabbitmq-reda-nubo   Started
```

✅ PostgreSQL está em `localhost:5434`
✅ RabbitMQ está em `localhost:5673` (AMQP) e `localhost:15673` (Dashboard)

### Terminal 1️⃣ — Rode as migrations (se necessário)

**Apenas** se:

- É a primeira vez rodando
- Alguém adicionou uma nova migration
- Você resetou o banco

```bash
alembic upgrade head
```

**Saída esperada:**

```
INFO  [alembic.runtime.migration] Context impl PostgreSQLImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL is supported...
```

### Terminal 1️⃣ — Suba a API (FastAPI)

```bash
uvicorn app.main:app --reload --port 8001
```

**Saída esperada:**

```
INFO:     Uvicorn running on http://127.0.0.1:8001
INFO:     Application startup complete
```

✅ A API está rodando e recarrega automaticamente quando você edita arquivos.

### Terminal 2️⃣ — Suba o Worker (em outro terminal)

**Abra um novo terminal**, ative o venv novamente, e rode:

```bash
python -m app.worker
```

**Saída esperada:**

```
[*] Waiting for messages in 'essay_corrections'...
```

✅ Agora as redações submetidas são processadas automaticamente!

---

## 🌐 Acessar a API

Com tudo rodando:

| O que            | URL                         | Descrição                   |
| ---------------- | --------------------------- | --------------------------- |
| **Documentação** | http://localhost:8001/docs  | Swagger UI interativa       |
| **Alternativa**  | http://localhost:8001/redoc | ReDoc (formato alternativo) |
| **Health Check** | http://localhost:8001/      | Confirma que API está viva  |
| **RabbitMQ**     | http://localhost:15673      | Dashboard (guest/guest)     |

---

## 🛑 Desligar Tudo

Quando terminar de desenvolver:

### Terminal 1 (FastAPI)

Pressione `Ctrl+C` para parar o uvicorn

### Terminal 2 (Worker)

Pressione `Ctrl+C` para parar o worker

### Desligar containers Docker

```bash
docker compose down
```

Para desligar tudo sem perder dados:

```bash
docker compose down
```

Para desligar tudo E apagar dados (limpar o banco):

```bash
docker compose down -v
```

---

## 🆘 Troubleshooting Rápido

### Erro: "Address already in use"

A porta já está sendo usada por outro processo.

```bash
# Liberar a porta 8001
lsof -ti:8001 | xargs kill -9

# Ou só mudar a porta
uvicorn app.main:app --reload --port 8002
```

### Erro: "Cannot connect to Docker daemon"

Docker não está rodando. Abra o **Docker Desktop** no seu PC.

### Erro: "psycopg2: database does not exist"

O PostgreSQL não está rodando. Execute:

```bash
docker compose up -d
```

### Erro: "Module 'app' not found"

O venv não foi ativado. Rode:

```bash
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows
```

### Redações não estão sendo processadas

Verifique se o worker está rodando em outro terminal:

```bash
python -m app.worker
```

Se não aparecer a mensagem `[*] Waiting for messages...`, o worker não está conectado ao RabbitMQ.

### Erro ao conectar RabbitMQ

Verifique se o container está rodando:

```bash
docker ps | grep rabbitmq
```

Se não aparecer, rode:

```bash
docker compose up -d
```

---

## 📝 Estrutura de Pastas ao Rodar

```
server/
├── venv/                    # Ambiente virtual
├── app/
│   ├── main.py              # Entrada da API
│   ├── worker.py            # Consumer RabbitMQ
│   ├── core/config.py       # Configurações (.env)
│   ├── db/                  # Modelos e banco
│   ├── api/routes/          # Endpoints
│   ├── services/            # Lógica de negócio
│   ├── adapters/            # Integrações (Gemini, etc)
│   └── ...
├── alembic/                 # Migrations
├── .env                     # Variáveis de ambiente ⚠️ NUNCA commitar
├── .env.example             # Template (safe commitar)
├── docker-compose.yml       # Definição dos containers
├── requirements.txt         # Dependências Python
└── docs/                    # Documentação
    ├── README.md
    ├── STARTUP.md           # Este arquivo
    ├── CORRECAO.md
    └── ...
```

---

## 🎓 Próximos Passos

1. **Testar a API**: Acesse http://localhost:8001/docs e experimente os endpoints
2. **Entender o fluxo**: Leia [docs/REDACAO.md](REDACAO.md) para saber como redações são corrigidas
3. **Debugging**: Use [docs/FORMATACAO.md](FORMATACAO.md) para padrões de código
4. **Mais detalhes**: Veja [docs/README.md](README.md) para documentação completa

---

## 💡 Dicas Úteis

### Rodando tudo numa linha (após setup)

```bash
docker compose up -d && \
uvicorn app.main:app --reload --port 8001
```

Em outro terminal:

```bash
python -m app.worker
```

### Resetar o banco (cuidado!)

```bash
docker compose down -v
docker compose up -d
alembic upgrade head
python seed.py  # Se tiver seed
```

### Ver logs em tempo real

```bash
# Logs do PostgreSQL
docker logs -f postgres-reda-nubo

# Logs do RabbitMQ
docker logs -f rabbitmq-reda-nubo

# Parar de ver logs: Ctrl+C
```

### Testar um endpoint rápido

```bash
curl http://localhost:8001/
```

Deve retornar algo como:

```json
{ "message": "RedaNubo API is running" }
```

---

**Dúvidas?** Veja a documentação completa em [docs/README.md](README.md) ou rode `alembic --help` para migrations.

Bom desenvolvimento! 🎉
