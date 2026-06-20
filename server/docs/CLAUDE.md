# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**RedaNubo** is an educational platform for ENEM essay correction. Students submit handwritten or typed essays; an AI pipeline (Google Gemini) transcribes and evaluates them across 5 ENEM competencies (C1–C5), and staff controls when results are released to students.

## Repository Structure

```
Codigo/
├── client/    # Next.js 16 frontend (TypeScript, Tailwind CSS)
└── server/    # FastAPI backend (Python 3.12, PostgreSQL, RabbitMQ)
Documentacao/  # Academic project documentation
```

## Commands

### Frontend (`Codigo/client/`)

```bash
npm run dev      # Dev server at http://localhost:3000
npm run build    # Production build
npm run lint     # ESLint check
npm run format   # Prettier + Tailwind class sorting
```

### Backend (`Codigo/server/`)

```bash
# Infrastructure (Docker required)
docker compose up -d          # Start PostgreSQL (port 5433) + RabbitMQ (ports 5672, 15672)

# Migrations
alembic upgrade head          # Apply pending migrations
alembic downgrade -1          # Roll back last migration

# Development — requires TWO separate terminals
uvicorn app.main:app --reload  # Terminal 1: API at http://localhost:8000/docs
python -m app.worker           # Terminal 2: RabbitMQ correction worker

# Code quality
ruff check --fix app/          # Lint and auto-fix
ruff format app/               # Format
```

**Critical**: The worker (`python -m app.worker`) must run alongside the API server. Without it, submitted essays stay queued in `UNDER_REVIEW` status indefinitely and email notifications are never sent.

## Environment Setup (Backend)

Copy `Codigo/server/.env.example` to `.env` and fill in:

| Variable | Description |
|---|---|
| `DB_*` | PostgreSQL connection (default: `localhost:5433`, db `reda-nubo-db`) |
| `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT config |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Google Gemini API (model: `gemini-2.5-flash`) |
| `USE_MOCK_FALLBACK` | Set `true` to use mock corrections when Gemini is unavailable |
| `CLOUDINARY_*` | Image hosting for profile photos / essay uploads |
| `SMTP_*` | Gmail SMTP for result notification emails (use App Password, not regular password) |
| `RABBITMQ_*` | Queue config (defaults: `localhost:5672`, `guest:guest`) |
| `CORS_ALLOWED_ORIGINS` | Frontend origin (`http://localhost:3000`) |

## Architecture

### Essay Correction Pipeline

```
Student submits essay
  → PATCH /essays/{id}/submit
  → essay.status = UNDER_REVIEW
  → Message published to RabbitMQ queue "essay_corrections"
  → Worker consumes message
  → Cascata: C2 → C1 → C3 → C4 → C5 (independent Gemini calls)
  → If C2 = 0: all other competencies are nullified (ENEM rule)
  → essay.status = CORRECTED
  → Staff releases: PATCH /themes/{id}/release-results
  → Student receives email + can view scores
```

### Backend Layers (`app/`)

- **`api/routes/`** — FastAPI route handlers (thin, delegate to services)
- **`services/`** — Business logic and orchestration
- **`repositories/`** — Database access via SQLAlchemy 2.0
- **`schemas/`** — Pydantic v2 request/response models
- **`models/`** — SQLAlchemy ORM entities
- **`adapters/competency/`** — 5 independent Gemini evaluators (one per ENEM competency C1–C5)
- **`adapters/correction/`** — Gemini API client
- **`adapters/transcription/`** — Gemini Vision + EasyOCR for handwriting
- **`adapters/mock/`** — Mock fallback data (used when `USE_MOCK_FALLBACK=true`)
- **`core/`** — Cross-cutting: config, JWT, email, RabbitMQ, Cloudinary, DI deps
- **`worker.py`** — Standalone async worker process (consumes RabbitMQ queue)

### Frontend Structure (`src/`)

- **`app/(private)/`** — Authenticated routes (students, ex-students, staff, professors)
- **`app/(public)/`** — Login and registration
- **`components/`** — Reusable UI components (PDF report, score badges, modals)
- **`providers/auth-provider.tsx`** — Auth context (JWT tokens, user role, login/logout)
- **`config/`** — Navigation links and role definitions

### Key Domain Rules

- **C2 nullification**: If Competency 2 scores 0 (student didn't address the essay theme), all other competency scores are set to null — this is a real ENEM rule.
- **Result release**: Scores are corrected asynchronously but only become visible to students after explicit staff action per theme.
- **Role system**: Users have roles `aluno` (student), `ex-aluno`, `funcionario` (staff), `professor`. Routes and UI are gated by role.

## Documentation

Detailed technical docs live in `Codigo/server/docs/`:
- `README.md` — Full setup guide, endpoint reference, troubleshooting
- `CORRECAO.md` — Multi-agent correction architecture and mock fallback
- `REDACAO.md` — Essay submission pipeline and endpoints
- `LIBERACAO.md` — Result release workflow
- `NOTIFICACOES.md` — Email notification setup
- `TRANSCRICAO.md` — Transcription (Gemini Vision + EasyOCR)
- `FORMATACAO.md` — Ruff linting rules and code style
- `INSTRUCOES.md` — Development guidelines and naming conventions
