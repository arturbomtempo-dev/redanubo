# RedaNubo

**RedaNubo** is a web platform for the **automated grading of ENEM essays** (ENEM is Brazil's national high school exam). It uses an architecture of **6 Artificial Intelligence agents** (five competency agents and one auditor agent) to evaluate argumentative essays the same way the exam's official human graders do. The platform covers the whole essay cycle: uploading a photo of the handwritten essay, AI transcription, review by the student, asynchronous grading through a queue, controlled release of the results by teachers and staff, and performance tracking over time.

The system is a monorepo with a **front-end** (Next.js) and a **REST API** (FastAPI) on top of PostgreSQL, RabbitMQ and Qdrant, with grading done by **Google Gemini**. It was built in partnership with the NGO **[Nubo Educação](https://nuboeducacao.org.br/)**, which serves more than 7,000 students, and the whole production infrastructure runs on free tiers.

---

## 🚧 Project Status

![Status](https://img.shields.io/badge/Status-Complete-2ea44f?style=for-the-badge)
![AI agents](https://img.shields.io/badge/AI_agents-6-007ec6?style=for-the-badge)
[![License](https://img.shields.io/badge/Code-MIT-007ec6?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](./LICENSE.md)
[![Docs license](https://img.shields.io/badge/Docs-CC_BY_4.0-007ec6?style=for-the-badge&logo=creativecommons&logoColor=white)](./docs/LICENSE.md)

![Next.js](https://img.shields.io/badge/Next.js-16-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-007ec6?style=for-the-badge&logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-007ec6?style=for-the-badge&logo=typescript&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-4-007ec6?style=for-the-badge&logo=tailwindcss&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-007ec6?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-007ec6?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-007ec6?style=for-the-badge&logo=postgresql&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-4-007ec6?style=for-the-badge&logo=rabbitmq&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-007ec6?style=for-the-badge&logo=qdrant&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-007ec6?style=for-the-badge&logo=googlegemini&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-Deploy-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-Deploy-007ec6?style=for-the-badge&logo=render&logoColor=white)

---

## 📚 Table of Contents

- [Project Status](#-project-status)
- [Table of Contents](#-table-of-contents)
- [Useful Links](#-useful-links)
- [About the Project](#-about-the-project)
- [AI Grading Agents](#-ai-grading-agents)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
  - [Diagrams](#diagrams)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Environment Variables](#-environment-variables)
    - [Back-end (FastAPI)](#back-end-fastapi)
    - [Front-end (Next.js)](#front-end-nextjs)
  - [Installing Dependencies](#-installing-dependencies)
  - [Database, Queue and Vector Search](#-database-queue-and-vector-search)
  - [Running the Application](#-running-the-application)
- [Deployment](#-deployment)
- [Project Structure](#-project-structure)
- [Code Quality](#-code-quality)
- [Documentation and References](#-documentation-and-references)
- [Authors](#-authors)
  - [Author](#author)
  - [Collaborators](#collaborators)
- [Contributing](#-contributing)
- [Acknowledgements](#-acknowledgements)
- [License](#-license)

---

## 🔗 Useful Links

- **Web app:** [redanubo.vercel.app](https://redanubo.vercel.app/)
  > The front-end in production, hosted on Vercel.
- **API:** [redanubo-api.onrender.com](https://redanubo-api.onrender.com/)
  > The production API on Render, with interactive documentation (Swagger) at [`/docs`](https://redanubo-api.onrender.com/docs).
- **Demo video:** [Watch on YouTube](https://youtu.be/rJp1p9CMEjc?si=_DarXVjhKDeKGZI9)
- **Documentation:** [system diagrams](./docs/README.md), [contribution guide](./CONTRIBUTING.md) and the [references](#-documentation-and-references) for the technologies used.

---

## 📝 About the Project

RedaNubo was created to solve a real, concrete problem of **[Nubo Educação](https://nuboeducacao.org.br/)**, a non-profit non-governmental organization (NGO) founded in 2020 to democratize access to quality education and ENEM preparation. In 2026, Nubo Educação already serves **more than 7,000 students**, which made it humanly impossible to grade by hand, competency by competency, the volume of essays its students write every week.

That pain gave rise to **RedaNubo**: a platform that transcribes, grades and returns detailed feedback on ENEM essays at scale, with quality equivalent to a trained human grader, in a fraction of the time and cost. The project was built to directly support Nubo Educação in its mission and, at the same time, as the product of the **Interdisciplinary Project IV** course of the **Software Engineering program at PUC Minas**.

The platform serves four user profiles, each with its own area and set of permissions:

- **Student:** uploads a photo of the handwritten essay, reviews the AI transcription, follows the grading status, sees scores and comments per competency (once released) and has a dashboard showing their progress over time.
- **Teacher:** creates and manages thematic axes and essay topics (with prompt texts in Markdown/HTML), follows the class's grading and adjusts specific remarks on the competencies evaluated by the AI.
- **Staff:** manages the AI agents' prompts (with versioning and rollback), controls when results are released per topic, tracks the estimated cost of AI usage and manages the relationship with alumni (testimonial CRM).
- **Alumni:** authenticated through a magic link sent by email, can submit a text testimonial and a photo about their experience with Nubo Educação.

---

## 🧠 AI Grading Agents

The core of RedaNubo is a **cascading multi-agent architecture**: instead of asking a single AI model to "grade the whole essay", each of the 5 official ENEM competencies is evaluated by a **specialized, independent agent**, with its own prompt, rubric and calibration. A sixth agent audits the whole set at the end. In total, **6 agents** make up the grading flow:

| Agent | Competency evaluated | What the agent analyzes |
| :---: | -------------------- | ----------------------- |
| **C1** | Command of standard written Portuguese | Mastery of the formal standard: spelling, grammar, punctuation and sentence construction. |
| **C2** | Understanding of the prompt | Understanding of the topic, adherence to the argumentative essay genre and use of legitimate sociocultural references. Evaluated **first** in the cascade: if the score is 0, the whole essay is voided. |
| **C3** | Selection, organization and interpretation of arguments | Quality, consistency and organization of the text plan and of the arguments presented. |
| **C4** | Knowledge of linguistic mechanisms | Textual cohesion: use of connectives and other cohesive devices between sentences and paragraphs. |
| **C5** | Intervention proposal | Feasibility, level of detail and respect for human rights in the proposed solution to the problem discussed. |
| **C6** | Final auditor (LLM-as-a-Judge) | Not an ENEM competency but an audit agent: it reviews the 5 scores together, checks their consistency and flags discrepancies before the final score is closed. |

**How the cascade works in practice:**

1. The execution order puts **C2** first (`C2 → C1 → C3 → C4 → C5 → C6`), because it decides whether the essay is voided.
2. If the C2 agent gives a score of 0 (complete departure from the topic, a text that is not argumentative, a blank essay or a full copy of the prompt texts), **every other competency automatically receives 0**, following the official ENEM voiding rule.
3. Each competency agent is implemented as an independent adapter (`Protocol` pattern), calls **Google Gemini** (`gemini-2.5-flash` by default) through a direct HTTP request, and returns a score (0 to 200) plus a written justification.
4. Optionally, each agent can be **calibrated with RAG** (Retrieval-Augmented Generation): before evaluating, the system retrieves essays on the same topic already graded by humans and injects their score and justification into the prompt as a calibration reference, without affecting the public API.
5. Processing is fully **asynchronous**, through a RabbitMQ queue: the student does not wait for the AI to respond, and a dedicated worker consumes the queue and runs the full cascade in the background.
6. For development and testing without token costs, there is a transparent **fallback with mock data**: if the call to Gemini fails, a simulated grading is returned instead, keeping the whole flow usable offline.

---

## ✨ Key Features

- **AI essay transcription:** upload of the handwritten essay photo, transcribed automatically with **Gemini Vision**, with manual review by the student before it is sent for grading.
- **Multi-agent grading with 6 AI agents:** a cascade of ENEM competencies C1 to C5 plus an auditor agent (C6), with an automatic voiding rule and optional RAG calibration.
- **Asynchronous grading through a queue:** submitting an essay publishes a task to RabbitMQ, processed by a dedicated worker, without blocking the student's experience.
- **Controlled release of results:** staff decide when a topic's scores become visible to students, with support for individual and bulk releases and for new partial releases for late submissions.
- **Email notification:** when results are released, the topic's students automatically receive an email with a direct link to their result, with no duplicate sends.
- **Topic and thematic axis management:** full CRUD of axes and essay topics, with prompt texts in **Markdown/HTML** (bold, headings, dividers, images with a description for the AI).
- **Student performance dashboard:** charts of the total score and the average per competency over time (Recharts).
- **PDF export:** grading and topic reports generated as PDF directly in the browser (`@react-pdf/renderer`).
- **Agent prompt management:** versioning of each competency's prompts, with history and the option to roll back to a previous version.
- **AI cost estimate:** tracking of token usage per call and of the estimated cost in BRL, with per-model prices configurable by staff.
- **Authentication and role-based access control:** email and password login with JWT (access and refresh tokens), plus **magic link** authentication for alumni.
- **Alumni testimonials:** alumni authenticated through a magic link can submit text testimonials and upload a photo, shown in a CRM panel for the Nubo team.

---

## 🧰 Tech Stack

### 💻 Front-end ([`client`](./client))

- **[Next.js 16](https://nextjs.org/)** (App Router) + **[React 19](https://react.dev/)**
- **TypeScript**
- **[Tailwind CSS 4](https://tailwindcss.com/)** with **shadcn/ui** and **@base-ui/react** as the component base
- **Axios**: centralized HTTP client (`src/lib/axios.ts`)
- **React Markdown** + **rehype-raw** + **rehype-sanitize**: Markdown/HTML support in the prompt texts
- **@react-pdf/renderer**: PDF grading and topic reports
- **Recharts**: performance dashboard charts
- **date-fns** and **react-day-picker**: date handling and selection
- **react-imask**: input masks (CPF, phone number, etc.)
- **lucide-react**: icons
- **sonner**: notifications (toasts)
- **class-variance-authority**, **clsx**, **tailwind-merge**: styling utilities
- **ESLint** + **Prettier** (with `prettier-plugin-tailwindcss`): code standards

### 🐍 Back-end ([`server`](./server))

- **Python 3.12+**
- **[FastAPI](https://fastapi.tiangolo.com/)** + **Uvicorn**: asynchronous web framework and ASGI server
- **SQLAlchemy 2.0** + **Alembic**: ORM and database migrations
- **PostgreSQL**: relational database
- **Pydantic v2** / **pydantic-settings**: data validation and settings from `.env`
- **python-jose**, **passlib**, **bcrypt**: JWT authentication and password hashing
- **pika**: RabbitMQ client (publishing to and consuming the grading queue)
- **httpx**: direct HTTP calls to the **Google Gemini** API (no heavy SDK)
- **Cloudinary**: upload and storage of essay and profile photos
- **EasyOCR** + **opencv-python-headless**: supporting OCR and fallback in the transcription pipeline
- **pybars4**: Handlebars email templates
- **Qdrant Client**: vector database used by the RAG layer
- **Ruff**: linting and code formatting

### 🔌 Infrastructure and DevOps

- **Docker Compose**: runs PostgreSQL, RabbitMQ and Qdrant locally
- **GitHub Actions**: keep-alive workflow that prevents Render's free tier from "sleeping"
- **Vercel**: front-end deployment
- **Render**: deployment of the API and of the grading worker
- **NeonDB**: managed PostgreSQL in production
- **CloudAMQP**: managed RabbitMQ in production
- **Qdrant Cloud**: managed vector database in production
- **Brevo**: transactional email in production

---

## 🧱 Architecture

RedaNubo is organized as a **monorepo** with two independent projects, `client/` (Next.js) and `server/` (FastAPI), which communicate exclusively over HTTP/JSON.

### Back-end: layered architecture

The server follows a **layered architecture**, with clearly separated responsibilities to make maintenance, testing and evolution easier:

- **`app/api/routes`**: defines the HTTP routes, input and output contracts and status codes.
- **`app/services`**: implements the business rules and orchestrates the use cases.
- **`app/repositories`**: data access through SQLAlchemy.
- **`app/schemas`**: request and response contracts (Pydantic).
- **`app/models`**: database entities.
- **`app/adapters`**: external integrations and the AI agents (Gemini, competencies, transcription), following the **Adapter pattern**: each agent implements a common `Protocol`, so AI providers can be swapped or added without changing routes or services.
- **`app/rag`**: the Retrieval-Augmented Generation layer, isolated from the agents behind the `EmbeddingProvider` and `VectorStore` interfaces, so the embedding model or the vector database can be swapped without touching the grading logic.
- **`app/handlers`** / **`app/exceptions`**: centralized handling of errors and domain exceptions.
- **`app/core`**: settings (`config.py`), JWT authentication, email and the RabbitMQ connection.
- **`app/utils`**: reusable utility functions.

**Key architectural decisions:**

- **Asynchronous grading through a queue (RabbitMQ):** submitting an essay (`PATCH /essays/{id}/submit`) only publishes a message to the `essay_corrections` queue; a dedicated **worker** (`python -m app.worker`) consumes that queue and runs the full cascade in the background. This keeps the API from being overloaded with 6 sequential AI calls per essay and removes Gemini rate limit issues. Locally, the API also starts a worker instance in a background thread (`app/main.py`, through `lifespan`) to simplify the development setup; in production, the worker runs as an **independent Render service** and can scale separately from the API.
- **Controlled release of results:** scores are stored but hidden until a staff member releases the topic, with fine-grained control per essay (`essays.results_released_at`), not only per topic, so new submissions after a release do not leak scores early.
- **Mock fallback for development:** with `USE_MOCK_FALLBACK=true` (the default), any failure of the Gemini API is intercepted and a simulated response is used instead, in both transcription and grading, so the full flow can be tested without spending API quota.
- **RAG as an optional, replaceable layer:** calibration with reference essays is disabled by default (`RAG_ENABLED=false`/`true` depending on the environment) and designed around interfaces, so the vector database (Qdrant) and the embedding provider (Gemini or a local BGE-m3) can be swapped without changing the competency agents.
- **Direct calls to the Gemini API through `httpx`:** instead of an official SDK, the grading adapter makes direct HTTP requests, which reduces dependencies and gives full control over timeouts, error handling and response parsing.

### Front-end: App Router and service layer

The front-end follows the **Next.js App Router** conventions:

- **`src/app/`**: pages and layouts organized in route groups: `(public)` (login, sign-up, magic link) and `(private)` (student, teacher, staff and alumni areas), each protected by a `RouteGuard` according to the user's role.
- **`src/components/`**: components reused across contexts, always following the `ComponentName/index.tsx` pattern with named exports (the `ui/` folder keeps the files generated by shadcn/ui).
- **`src/app/**/_components/`**: components used by a single route, kept next to the page that uses them, with the same `ComponentName/index.tsx` pattern.
- **`src/lib/`**: the single Axios instance (`axios.ts`) and one service per domain (`essay-service.ts`, `theme-service.ts`, `user-service.ts`, etc.), concentrating the whole integration with the API.
- **`src/hooks/`** and **`src/providers/`**: custom hooks and the authentication context (`auth-provider.tsx`) shared across the application.
- **`src/config/`**: navigation per user role and shared constants such as the competency labels.

### Diagrams

The main modeling diagrams are available below and described in the [documentation directory](./docs/README.md).

|                                          Use case diagram                                          |                                        Logical data model                                         |
| :------------------------------------------------------------------------------------------------: | :-----------------------------------------------------------------------------------------------: |
| <img src="docs/use-case-diagram.png" alt="RedaNubo use case diagram" width="400"> | <img src="docs/logical-data-model.png" alt="RedaNubo logical data model" width="400"> |

|                                    Entity-relationship model (ERD)                                    |
| :---------------------------------------------------------------------------------------------------: |
| <img src="docs/entity-relationship-model.jpg" alt="RedaNubo entity-relationship model" width="800"> |

---

## 🔧 Getting Started

### Prerequisites

- **Python 3.12+**
- **Node.js 20 LTS** (or later) and **npm**
- **Docker Desktop** (or Docker Engine + Compose): for local PostgreSQL, RabbitMQ and Qdrant
- **Git**

### 🔑 Environment Variables

#### Back-end (FastAPI)

Copy `server/.env.example` to `server/.env` and fill in the values. Full list (`app/core/config.py`):

| Variable | Default | Description |
| --- | --- | --- |
| `DB_USER` | - | PostgreSQL user |
| `DB_PASSWORD` | - | PostgreSQL password |
| `DB_HOST` | - | PostgreSQL host (`localhost` locally, the NeonDB host in production) |
| `DB_PORT` | `5432` | PostgreSQL port (`5434` when using the local `docker-compose.yml`) |
| `DB_NAME` | - | Database name |
| `SECRET_KEY` | - | Secret key used to sign the JWT tokens |
| `ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `120` | Access token expiration time |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` | Origins allowed by CORS (comma-separated) |
| `CLOUDINARY_CLOUD_NAME` | - | Cloudinary account name (photo uploads) |
| `CLOUDINARY_API_KEY` | - | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | - | Cloudinary API secret |
| `GEMINI_API_KEY` | - | Google Gemini API key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model used for grading and transcription |
| `GEMINI_TIMEOUT_SECONDS` | `20` (`200` recommended in production) | Timeout of the Gemini calls. Low values cause 504 errors on full evaluations |
| `ENABLE_JUDGE_AGENT` | `true` | Turns the C6 auditor agent (LLM-as-a-Judge) on or off |
| `JUDGE_MAX_SCORE_DELTA` | `40` | Maximum score delta tolerated by the auditor agent before flagging an inconsistency |
| `USE_MOCK_FALLBACK` | `true` | Enables the mock data fallback when the Gemini API fails |
| `RAG_ENABLED` | `false` | Turns RAG calibration on or off |
| `RAG_TOP_K` | `3` | Number of reference essays retrieved per evaluation |
| `RAG_SCORE_FLOOR` | `0.5` | Minimum (cosine) similarity for a reference to be injected |
| `RAG_JUSTIFICATION_CHAR_LIMIT` | `600` | Truncation of each reference justification in the prompt |
| `RAG_EMBEDDING_PROVIDER` | `gemini` | Embedding provider (`gemini` or a local `bge-m3`) |
| `RAG_EMBEDDING_MODEL` | `text-embedding-004` | Embedding model used |
| `RAG_VECTOR_STORE` | `qdrant` | Vector database implementation used |
| `QDRANT_HOST` / `QDRANT_PORT` | `localhost` / `6333` | Connection to the local Qdrant |
| `QDRANT_URL` / `QDRANT_API_KEY` | - | Connection to Qdrant Cloud (production) |
| `QDRANT_COLLECTION` | `redacoes_referencia` | Vector collection name |
| `RABBITMQ_HOST` | `localhost` | RabbitMQ broker host |
| `RABBITMQ_PORT` | `5672` | AMQP port (`5673` when using the local `docker-compose.yml`) |
| `RABBITMQ_USER` | `guest` | RabbitMQ user |
| `RABBITMQ_PASSWORD` | `guest` | RabbitMQ password |
| `RABBITMQ_VHOST` | `/` | Virtual host (on the CloudAMQP free tier, it is the same as `RABBITMQ_USER`) |
| `CORRECTION_QUEUE` | `essay_corrections` | Grading queue name |
| `SMTP_HOST` | `smtp.gmail.com` | SMTP host for sending email in development |
| `SMTP_PORT` | `587` | SMTP port |
| `SMTP_USER` / `SMTP_PASSWORD` | - | Gmail credentials (with an App Password) for local development |
| `BREVO_API_KEY` | - | Brevo API key, used instead of SMTP in production |
| `USD_TO_BRL` | `5.0` | Exchange rate used in the AI cost estimate |
| `COST_ESTIMATE_WINDOW_SIZE` | `50` | Window of recent gradings used in the cost estimate |

#### Front-end (Next.js)

Copy `client/.env.example` to `client/.env` and adjust it to your environment:

| Variable | Default | Description |
| --- | --- | --- |
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8001` | Base URL of the back-end API |

In production (Vercel), this variable points to the API hosted on Render (`https://redanubo-api.onrender.com`).

### 📦 Installing Dependencies

**Front-end:**

```bash
cd client
npm install
```

**Back-end:**

```bash
cd server
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt   # development tools (Ruff, pytest)
```

> To run the RAG layer with local embeddings (`RAG_EMBEDDING_PROVIDER=bge-m3`), also install `requirements-rag.txt`. With the default provider (`gemini`), this step is not needed and avoids installing `sentence-transformers`/`torch` (~2GB).

### 💾 Database, Queue and Vector Search

`server/docker-compose.yml` starts the three infrastructure services used in local development:

```bash
cd server
docker compose up -d
```

| Service | Container | Port(s) | Purpose |
| --- | --- | --- | --- |
| PostgreSQL | `postgres-reda-nubo` | `5434` (host) → `5432` | Main database |
| RabbitMQ | `rabbitmq-reda-nubo` | `5673` (AMQP) and `15673` (web dashboard) | Asynchronous grading queue |
| Qdrant | `qdrant-reda-nubo` | `6333` (HTTP) and `6334` (gRPC) | RAG vector database (optional) |

The RabbitMQ management dashboard is available at [http://localhost:15673](http://localhost:15673) (default user and password: `guest`/`guest`).

With the containers running, apply the migrations and, optionally, seed the database with sample data:

```bash
alembic upgrade head
python seed.py   # idempotent: can be run as many times as you like
```

### ⚡ Running the Application

> **Note:** the grading worker is also started automatically in an internal thread when the API starts (`app/main.py`), so running only Terminal 1 is enough to test the full flow locally. Still, to mirror the production topology, where the API and the worker are independent processes and services, running the worker in a separate terminal (Terminal 2) is recommended.

**Terminal 1: back-end (FastAPI)**

```bash
cd server
uvicorn app.main:app --reload --port 8001
```

The API is available at [http://localhost:8001](http://localhost:8001), with interactive documentation at [http://localhost:8001/docs](http://localhost:8001/docs).

**Terminal 2: grading worker (optional, recommended)**

```bash
cd server
python -m app.worker
```

**Terminal 3: front-end (Next.js)**

```bash
cd client
npm run dev
```

The front-end is available at [http://localhost:3000](http://localhost:3000).

---

## 🚀 Deployment

The application runs in production exclusively on **free tools**, chosen to make the first tests of the platform possible during its academic development. Later on, the **Nubo Educação** team plans to integrate RedaNubo directly into the NGO's existing platform infrastructure.

| Layer | Provider | Details |
| --- | --- | --- |
| **Front-end** | [Vercel](https://vercel.com) | Automatic deployment on every push to the `main` branch, with security headers and cache/redirect rules defined in `client/vercel.json`. |
| **API and worker** | [Render](https://render.com) | Two services defined in `server/render.yaml`, sharing the same source code: `redanubo-api` (free plan, runs `uvicorn`) and `redanubo-worker` (starter plan, runs `python -m app.worker` consuming the grading queue). |
| **Database** | [NeonDB](https://neon.tech) | Managed PostgreSQL, free plan. |
| **Message queue** | [CloudAMQP](https://www.cloudamqp.com) | Managed RabbitMQ, free "Little Lemur" plan. |
| **Vector search (RAG)** | [Qdrant Cloud](https://cloud.qdrant.io) | Free plan, used for the optional calibration of the agents. |
| **Transactional email** | [Brevo](https://www.brevo.com) | Used in production instead of SMTP, because Render's free plan blocks the standard SMTP port. |

All production credentials are set directly in the Render dashboard. The `render.yaml` file only declares which variables exist (`sync: false` means the value is filled in manually and never committed to the repository).

Because Render's free plan puts the API to "sleep" after a period of inactivity, a **GitHub Actions** workflow (`.github/workflows/keep-alive.yml`) pings `/health` every 5 minutes to keep the service awake.

---

## 📂 Project Structure

```
.
├── .github/
│   └── workflows/
│       └── keep-alive.yml        # Periodic ping that keeps the Render API awake
├── CONTRIBUTING.md                # Contribution guide (branching, commits, pull requests)
├── LICENSE.md                     # MIT license for the source code
├── docs/                          # Modeling diagrams and the CC BY 4.0 license for the documentation
│
├── client/                        # Front-end (Next.js)
│   ├── .env.example
│   ├── vercel.json                # Vercel deployment settings (headers, cache, redirects)
│   ├── package.json
│   └── src/
│       ├── app/
│       │   ├── (public)/          # login, cadastro (sign-up), magic-link
│       │   └── (private)/         # aluno (student), professor (teacher), funcionario (staff), ex-aluno (alumni)
│       ├── components/            # Reusable components (ComponentName/index.tsx)
│       ├── config/                # Navigation per user profile and shared constants
│       ├── hooks/                 # Custom hooks
│       ├── lib/                   # Axios instance + API integration services
│       ├── providers/             # Authentication context
│       ├── types/                 # Shared TypeScript types
│       └── utils/                 # Utility functions
│
└── server/                        # Back-end (FastAPI)
    ├── .env.example
    ├── render.yaml                 # Render deployment settings (API + worker)
    ├── docker-compose.yml          # PostgreSQL + RabbitMQ + Qdrant (local environment)
    ├── requirements.txt / requirements-dev.txt / requirements-rag.txt
    ├── seed.py                     # Seeds the database with sample data (idempotent)
    ├── alembic/                    # Database migrations
    ├── scripts/                    # Maintenance utilities (RAG ingestion, grading benchmark, prompt sync)
    └── app/
        ├── main.py                 # API entry point (also starts the background worker)
        ├── worker.py                # RabbitMQ queue consumer (standalone process)
        ├── api/routes/              # HTTP endpoints per domain
        ├── services/                # Business rules and use case orchestration
        ├── repositories/            # Data access through SQLAlchemy
        ├── schemas/                 # Request and response contracts (Pydantic)
        ├── models/                  # Database entities
        ├── adapters/
        │   ├── competency/          # Agents C1 to C5 + auditor agent C6
        │   ├── correction/          # Gemini integration (general grading)
        │   ├── transcription/       # Gemini Vision integration
        │   └── mock/                # Mock fallback data
        ├── rag/
        │   ├── embeddings/          # EmbeddingProvider implementations
        │   └── vectorstores/        # VectorStore implementations (Qdrant)
        ├── core/                    # Settings, JWT, email and the RabbitMQ connection
        ├── handlers/ / exceptions/  # Centralized error handling
        ├── db/                      # SQLAlchemy session and model registry
        ├── templates/email/         # Handlebars email templates
        └── utils/                   # Utility functions
```

---

## 🧪 Code Quality

- **Back-end:** formatting and linting are enforced by **Ruff**, configured in `server/pyproject.toml` (line length 88, rules `E`, `F`, `I`, `B`, `UP`, single quotes). To format and fix everything:
  ```bash
  cd server
  ./venv/bin/ruff format .
  ./venv/bin/ruff check . --fix
  ```
  The development dependencies (`requirements-dev.txt`) also include `pytest` and `pytest-mock`, available for writing automated API tests.
- **Front-end:** code standards are enforced by **ESLint** and **Prettier** (with `prettier-plugin-tailwindcss`, which sorts Tailwind classes automatically):
  ```bash
  cd client
  npm run lint
  npm run format
  ```

---

## 🔗 Documentation and References

- **Front-end framework and library:** [Next.js documentation](https://nextjs.org/docs) and [React](https://react.dev/reference/react)
- **Styling:** [Tailwind CSS](https://tailwindcss.com/docs) and [shadcn/ui](https://ui.shadcn.com/)
- **Back-end framework:** [FastAPI documentation](https://fastapi.tiangolo.com/)
- **ORM and migrations:** [SQLAlchemy](https://docs.sqlalchemy.org/) and [Alembic](https://alembic.sqlalchemy.org/)
- **Messaging:** [RabbitMQ](https://www.rabbitmq.com/docs)
- **Vector search:** [Qdrant](https://qdrant.tech/documentation/)
- **AI:** [Google Gemini API](https://ai.google.dev/gemini-api/docs)
- **Deployment:** [Vercel](https://vercel.com/docs), [Render](https://render.com/docs), [NeonDB](https://neon.tech/docs), [CloudAMQP](https://www.cloudamqp.com/docs/index.html)
- **Style guide:** [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) and the [contribution guide](./CONTRIBUTING.md)

---

## 👥 Authors

### Author

| 👤 Name | 🖼️ Photo | :octocat: GitHub | 💼 LinkedIn | 📤 Gmail |
| ------- | -------- | ---------------- | ----------- | -------- |
| Artur Bomtempo Colen | <div align="center"><img src="https://avatars.githubusercontent.com/u/96635074?v=4" width="70" alt="Artur Bomtempo Colen"></div> | <div align="center"><a href="https://github.com/arturbomtempo-dev"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> | <div align="center"><a href="https://www.linkedin.com/in/artur-bomtempo/"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/linkedin.png" width="50" alt="LinkedIn"></a></div> | <div align="center"><a href="mailto:arturbcolen@gmail.com"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/gmail.png" width="60" alt="Gmail"></a></div> |

### Collaborators

RedaNubo was built as a team project. These are the students who developed it together with the author.

| 👤 Name | 🖼️ Photo | :octocat: GitHub |
| ------- | -------- | ---------------- |
| Eduarda Vieira Gonçalves | <div align="center"><img src="https://avatars.githubusercontent.com/u/159597766?v=4" width="70" alt="Eduarda Vieira Gonçalves"></div> | <div align="center"><a href="https://github.com/eduardavieira-dev"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> |
| Eric Gregório Leal | <div align="center"><img src="https://avatars.githubusercontent.com/u/181984841?v=4" width="70" alt="Eric Gregório Leal"></div> | <div align="center"><a href="https://github.com/Eric-Leal"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> |
| Giuliano Libanio Beghini Percope | <div align="center"><img src="https://avatars.githubusercontent.com/u/112990487?v=4" width="70" alt="Giuliano Libanio Beghini Percope"></div> | <div align="center"><a href="https://github.com/GiulianoLBP"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> |
| Laura Campos Pontara Lopes | <div align="center"><img src="https://avatars.githubusercontent.com/u/179180583?v=4" width="70" alt="Laura Campos Pontara Lopes"></div> | <div align="center"><a href="https://github.com/LauraPontara"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> |

---

## 🤝 Contributing

Contributions are welcome. The short version:

1. Fork the project.
2. Create a branch for your change (`git checkout -b feat/my-feature`).
3. Commit your changes using [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) (`git commit -m 'feat: add my feature'`).
4. Push the branch (`git push origin feat/my-feature`).
5. Open a **Pull Request**.

Before opening it, run `ruff format` and `ruff check` in `server` and `lint` and `format` in `client`. Branch naming, commit rules and the review process are described in [`CONTRIBUTING.md`](./CONTRIBUTING.md).

---

## 🙏 Acknowledgements

RedaNubo started as a team project of the Software Engineering course at PUC Minas, built in partnership with [Nubo Educação](https://nuboeducacao.org.br/), which opened the doors of its real operation so the project could be born with purpose and an impact on the lives of thousands of students. This repository would not exist without the people involved:

- **The team:** the [collaborators](#collaborators) who designed, built and tested the project together with the author.
- [**Software Engineering at PUC Minas**](https://www.pucminas.br/): for the academic structure, the interdisciplinary project format and the emphasis on sound engineering practices.
- **Open source communities:** the maintainers of Next.js, FastAPI, SQLAlchemy, RabbitMQ, Qdrant and the many libraries that make a project like this possible on free tiers.

---

## 📄 License

The source code is distributed under the **[MIT License](./LICENSE.md)**. The documentation, diagrams and images in [`docs`](./docs) are licensed under **[CC BY 4.0](./docs/LICENSE.md)**.
