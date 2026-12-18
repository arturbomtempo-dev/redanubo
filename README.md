# RedaNubo

O **RedaNubo** é uma plataforma web para **correção automatizada de redações do ENEM**, que utiliza uma arquitetura de **6 agentes de Inteligência Artificial** (cinco agentes de competência e um agente auditor) para avaliar redações dissertativo-argumentativas nos mesmos moldes da correção humana oficial do exame. A plataforma cobre todo o ciclo da redação: envio da foto manuscrita, transcrição por IA, revisão pelo aluno, correção assíncrona em fila, liberação controlada dos resultados pelo professor/funcionário e acompanhamento de desempenho ao longo do tempo.

O sistema é um monorepo com um **front-end** (Next.js) e uma **API REST** (FastAPI) sobre PostgreSQL, RabbitMQ e Qdrant, com correção feita pelo **Google Gemini**. Foi desenvolvido em parceria com a ONG **[Nubo Educação](https://nuboeducacao.org.br/)**, que atende mais de 7.000 alunos, e toda a infraestrutura de produção roda em planos gratuitos.

---

## 🚧 Status do Projeto

![Status](https://img.shields.io/badge/Status-Concluído-2ea44f?style=for-the-badge)
[![Keep-alive](https://img.shields.io/github/actions/workflow/status/arturbomtempo-dev/reda-nubo/keep-alive.yml?branch=main&label=keep-alive&style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/arturbomtempo-dev/reda-nubo/actions/workflows/keep-alive.yml)
![Agentes de IA](https://img.shields.io/badge/Agentes_de_IA-6-007ec6?style=for-the-badge)
![GitHub last commit](https://img.shields.io/github/last-commit/arturbomtempo-dev/reda-nubo?color=007ec6&style=for-the-badge)
[![Licença](https://img.shields.io/badge/Licença-CC_BY_4.0-007ec6?style=for-the-badge&logo=creativecommons&logoColor=white)](#-licença)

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

## 📚 Índice

- [Status do Projeto](#-status-do-projeto)
- [Índice](#-índice)
- [Links Úteis](#-links-úteis)
- [Sobre o Projeto](#-sobre-o-projeto)
- [Agentes de Correção com IA](#-agentes-de-correção-com-ia)
- [Funcionalidades Principais](#-funcionalidades-principais)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Arquitetura](#-arquitetura)
  - [Diagramas do Sistema](#diagramas-do-sistema)
- [Instalação e Execução](#-instalação-e-execução)
  - [Pré-requisitos](#pré-requisitos)
  - [Variáveis de Ambiente](#-variáveis-de-ambiente)
    - [Back-end (FastAPI)](#back-end-fastapi)
    - [Front-end (Next.js)](#front-end-nextjs)
  - [Instalação de Dependências](#-instalação-de-dependências)
  - [Banco de Dados, Fila e Busca Vetorial](#-banco-de-dados-fila-e-busca-vetorial)
  - [Como Executar a Aplicação](#-como-executar-a-aplicação)
- [Deploy](#-deploy)
- [Estrutura de Pastas](#-estrutura-de-pastas)
- [Qualidade de Código](#-qualidade-de-código)
- [Documentações e Referências](#-documentações-e-referências)
- [Autores](#-autores)
  - [Autor](#autor)
  - [Colaboradores](#colaboradores)
- [Contribuição](#-contribuição)
- [Agradecimentos](#-agradecimentos)
- [Licença](#-licença)

---

## 🔗 Links Úteis

- 🌐 **Aplicação web:** [redanubo.vercel.app](https://redanubo.vercel.app/)
  > O front-end em produção, hospedado na Vercel.
- 🖥️ **API:** [redanubo-api.onrender.com](https://redanubo-api.onrender.com/)
  > A API em produção no Render, com documentação interativa (Swagger) em [`/docs`](https://redanubo-api.onrender.com/docs).
- 🎬 **Vídeo de apresentação:** [Assista no YouTube](https://youtu.be/rJp1p9CMEjc?si=_DarXVjhKDeKGZI9)
- 📖 **Documentação:** [Diagramas do sistema](#diagramas-do-sistema) e as [referências](#-documentações-e-referências) das tecnologias utilizadas.

---

## 📝 Sobre o Projeto

O RedaNubo nasceu para resolver um problema real e concreto da **[Nubo Educação](https://nuboeducacao.org.br/)**, uma organização não governamental (ONG) sem fins lucrativos fundada em 2020, com foco em democratizar o acesso à educação de qualidade e à preparação para o ENEM. Em 2026, a Nubo Educação já atende **mais de 7.000 alunos**, o que tornou humanamente inviável corrigir manualmente, competência por competência, o volume de redações produzidas semanalmente por essa base de estudantes.

Foi a partir dessa dor que surgiu a ideia do **RedaNubo**: uma plataforma capaz de transcrever, corrigir e devolver feedback detalhado sobre redações do ENEM em escala, com qualidade equivalente à de um corretor humano treinado, mas em uma fração do tempo e do custo. O projeto foi desenvolvido para apoiar diretamente a Nubo Educação em sua missão e, ao mesmo tempo, como o produto da disciplina **Trabalho Interdisciplinar IV**, do curso de **Engenharia de Software da PUC Minas**.

A plataforma atende quatro perfis de usuário, cada um com sua própria área e conjunto de permissões:

- **Aluno** - envia a foto da redação manuscrita, revisa a transcrição feita pela IA, acompanha o status da correção, visualiza notas e comentários por competência (quando liberados) e acessa um dashboard de evolução ao longo do tempo.
- **Professor** - cria e gerencia eixos temáticos e temas de redação (com textos motivadores em Markdown/HTML), acompanha as correções da turma e ajusta observações pontuais nas competências avaliadas pela IA.
- **Funcionário** - administra os prompts dos agentes de IA (com versionamento e downgrade), controla a liberação dos resultados por tema, acompanha o custo estimado de uso da IA e gerencia o relacionamento com ex-alunos (CRM de depoimentos).
- **Ex-aluno (Alumni)** - autenticado via magic link enviado por e-mail, pode registrar um depoimento em texto e foto sobre sua experiência com a Nubo Educação.

---

## 🧠 Agentes de Correção com IA

O núcleo do RedaNubo é uma **arquitetura multiagente em cascata**: em vez de pedir para um único modelo de IA "corrigir a redação inteira", cada uma das 5 competências oficiais do ENEM é avaliada por um **agente especializado e independente**, com seu próprio prompt, sua própria rubrica e sua própria calibração. Um sexto agente audita o conjunto no final. Ao todo, portanto, **6 agentes** compõem o fluxo de correção:

| Agente | Competência avaliada | O que o agente analisa |
| :----: | --------------------- | ----------------------- |
| **C1** | Norma padrão da língua escrita | Domínio da norma culta - ortografia, gramática, pontuação e construção sintática. |
| **C2** | Compreensão da proposta | Entendimento do tema, adequação ao gênero dissertativo-argumentativo e uso de repertório sociocultural legitimado. Avaliado **com prioridade** na cascata: se a nota for 0, a redação inteira é anulada. |
| **C3** | Seleção, organização e interpretação de argumentos | Qualidade, consistência e organização do projeto de texto e da argumentação apresentada. |
| **C4** | Conhecimento dos mecanismos linguísticos | Coesão textual - uso de conectivos e demais recursos coesivos entre frases e parágrafos. |
| **C5** | Proposta de intervenção | Viabilidade, detalhamento e respeito aos direitos humanos da proposta de solução para o problema abordado. |
| **C6** | Auditor final (LLM-as-a-Judge) | Não é uma competência do ENEM, mas um agente de auditoria: revisa as 5 notas emitidas em conjunto, verifica consistência entre elas e sinaliza discrepâncias antes de a nota final ser fechada. |

**Como a cascata funciona na prática:**

1. A ordem de execução prioriza a **C2** (`C2 → C1 → C3 → C4 → C5 → C6`), pois ela decide se a redação será anulada.
2. Se o agente C2 atribuir nota 0 (fuga total ao tema, texto não dissertativo-argumentativo, em branco ou cópia integral dos textos motivadores), **todas as demais competências recebem 0 automaticamente** - regra oficial de anulação do ENEM.
3. Cada agente de competência é implementado como um adapter independente (padrão `Protocol`), chama o **Google Gemini** (`gemini-2.5-flash` por padrão) via requisição HTTP direta, e retorna uma nota (0 a 200) mais uma justificativa textual.
4. Opcionalmente, cada agente pode ser **calibrado por RAG** (Retrieval-Augmented Generation): antes de avaliar, o sistema busca redações do mesmo tema já corrigidas por humanos e injeta a nota/justificativa delas como referência de calibragem no prompt - sem que isso afete a API pública.
5. O processamento é inteiramente **assíncrono**, via fila RabbitMQ: o aluno não espera a IA responder, e um worker dedicado consome a fila e roda a cascata completa em segundo plano.
6. Para desenvolvimento e testes sem custo de tokens, existe um **fallback com dados mockados** transparente: se a chamada ao Gemini falhar, uma correção simulada é retornada no lugar, mantendo o fluxo completo utilizável offline.

---

## ✨ Funcionalidades Principais

- **Transcrição de redação por IA:** upload da foto da redação manuscrita, transcrita automaticamente via **Gemini Vision**, com revisão manual pelo aluno antes do envio para correção.
- **Correção multiagente com 6 agentes de IA:** cascata de competências C1–C5 do ENEM mais um agente auditor (C6), com regra de anulação automática e calibragem opcional via RAG.
- **Correção assíncrona via fila:** envio da redação publica uma tarefa no RabbitMQ, processada por um worker dedicado, sem travar a experiência do aluno.
- **Liberação controlada de resultados:** o funcionário decide quando as notas de um tema ficam visíveis aos alunos, com suporte a liberação individual, em massa e a novas liberações parciais para submissões tardias.
- **Notificação por e-mail:** ao liberar os resultados, os alunos do tema recebem automaticamente um e-mail com link direto para o resultado, sem duplicidade de envios.
- **Gestão de temas e eixos temáticos:** CRUD completo de eixos e temas de redação, com textos motivadores em **Markdown/HTML** (negrito, títulos, divisórias, imagens com descrição para a IA).
- **Dashboard de desempenho do aluno:** gráficos de evolução da nota total e da média por competência ao longo do tempo (Recharts).
- **Exportação em PDF:** geração de relatórios de correção e de temas em PDF diretamente no navegador (`@react-pdf/renderer`).
- **Gestão de prompts dos agentes:** versionamento dos prompts de cada competência, com histórico e possibilidade de downgrade para uma versão anterior.
- **Estimativa de custo de IA:** rastreamento do consumo de tokens por chamada e cálculo do custo estimado em BRL, com preços por modelo configuráveis por um funcionário.
- **Autenticação e controle de acesso por papel:** login com e-mail/senha e JWT (access + refresh token), além de autenticação via **magic link** para ex-alunos.
- **Depoimentos de ex-alunos:** ex-alunos autenticados via magic link podem registrar depoimentos em texto e enviar uma foto, exibidos em um painel de CRM para a equipe da Nubo.

---

## 🧰 Tecnologias Utilizadas

### 💻 Front-end ([`client`](./client))

- **[Next.js 16](https://nextjs.org/)** (App Router) + **[React 19](https://react.dev/)**
- **TypeScript**
- **[Tailwind CSS 4](https://tailwindcss.com/)** com **shadcn/ui** e **@base-ui/react** como base de componentes
- **Axios** - cliente HTTP centralizado (`src/lib/axios.ts`)
- **React Markdown** + **rehype-raw** + **rehype-sanitize** - suporte a Markdown/HTML nos textos motivadores
- **@react-pdf/renderer** - geração de relatórios de correção/tema em PDF
- **Recharts** - gráficos do dashboard de desempenho
- **date-fns** e **react-day-picker** - manipulação e seleção de datas
- **react-imask** - máscaras de input (CPF, telefone, etc.)
- **lucide-react** - ícones
- **sonner** - notificações (toasts)
- **class-variance-authority**, **clsx**, **tailwind-merge** - utilitários de estilização
- **ESLint** + **Prettier** (com `prettier-plugin-tailwindcss`) - padronização de código

### 🖥️ Back-end ([`server`](./server))

- **Python 3.12+**
- **[FastAPI](https://fastapi.tiangolo.com/)** + **Uvicorn** - framework web assíncrono e servidor ASGI
- **SQLAlchemy 2.0** + **Alembic** - ORM e migrações de banco de dados
- **PostgreSQL** - banco de dados relacional
- **Pydantic v2** / **pydantic-settings** - validação de dados e configurações via `.env`
- **python-jose**, **passlib**, **bcrypt** - autenticação JWT e hashing de senhas
- **pika** - cliente RabbitMQ (publicação e consumo da fila de correções)
- **httpx** - chamadas HTTP diretas à API do **Google Gemini** (sem SDK pesado)
- **Cloudinary** - upload e armazenamento das fotos de redação e de perfil
- **EasyOCR** + **opencv-python-headless** - OCR de apoio/fallback no pipeline de transcrição
- **pybars4** - templates de e-mail em Handlebars
- **Qdrant Client** - banco vetorial usado pela camada de RAG
- **Ruff** - lint e formatação de código

### ⚙️ Infraestrutura e DevOps

- **Docker Compose** - orquestra PostgreSQL, RabbitMQ e Qdrant em ambiente local
- **GitHub Actions** - workflow de keep-alive que evita o "sono" do plano gratuito do Render
- **Vercel** - deploy do front-end
- **Render** - deploy da API e do worker de correções
- **NeonDB** - PostgreSQL gerenciado em produção
- **CloudAMQP** - RabbitMQ gerenciado em produção
- **Qdrant Cloud** - banco vetorial gerenciado em produção
- **Brevo** - envio de e-mail transacional em produção

---

## 🧱 Arquitetura

O RedaNubo é organizado como um **monorepo** com dois projetos independentes - `client/` (Next.js) e `server/` (FastAPI) - que se comunicam exclusivamente por HTTP/JSON.

### Back-end: arquitetura em camadas

O servidor segue uma **arquitetura em camadas**, separando claramente responsabilidades para facilitar manutenção, testes e evolução:

- **`app/api/routes`** - define as rotas HTTP, contratos de entrada/saída e status codes.
- **`app/services`** - implementa as regras de negócio e orquestra os casos de uso.
- **`app/repositories`** - acesso a dados via SQLAlchemy.
- **`app/schemas`** - contratos de request/response (Pydantic).
- **`app/models`** - entidades do banco de dados.
- **`app/adapters`** - integrações externas e os agentes de IA (Gemini, competências, transcrição), seguindo o **padrão Adapter**: cada agente implementa um `Protocol` comum, permitindo trocar ou adicionar provedores de IA sem alterar rotas ou serviços.
- **`app/rag`** - camada de Retrieval-Augmented Generation, isolada dos agentes por trás das interfaces `EmbeddingProvider` e `VectorStore`, para permitir trocar o modelo de embedding ou o banco vetorial sem tocar na lógica de correção.
- **`app/handlers`** / **`app/exceptions`** - tratamento centralizado de erros e exceções de domínio.
- **`app/core`** - configurações (`config.py`), autenticação JWT, e-mail e conexão com RabbitMQ.
- **`app/utils`** - funções utilitárias reutilizáveis.

**Decisões arquiteturais importantes:**

- **Correção assíncrona via fila (RabbitMQ):** submeter uma redação (`PATCH /essays/{id}/submit`) apenas publica uma mensagem na fila `essay_corrections`; um **worker** dedicado (`python -m app.worker`) consome essa fila e executa a cascata completa em segundo plano. Isso evita sobrecarregar a API com 6 chamadas sequenciais de IA por redação e elimina problemas de rate limit do Gemini. Localmente, a API também inicia uma instância do worker em uma thread de background (`app/main.py`, via `lifespan`) para simplificar o setup de desenvolvimento; em produção, o worker roda como um **serviço Render independente**, podendo escalar separadamente da API.
- **Liberação controlada de resultados:** as notas ficam armazenadas, mas ocultas, até um funcionário liberar o tema - controle fino por redação individual (`essays.results_released_at`), não apenas por tema, permitindo que novos envios após uma liberação não vazem notas prematuramente.
- **Fallback mockado para desenvolvimento:** com `USE_MOCK_FALLBACK=true` (padrão), qualquer falha na API do Gemini é interceptada e uma resposta simulada é usada no lugar - tanto na transcrição quanto na correção - permitindo testar o fluxo completo sem gastar cota da API.
- **RAG como camada opcional e substituível:** a calibragem por redações de referência é desabilitada por padrão (`RAG_ENABLED=false`/`true` conforme ambiente) e desenhada via interfaces, para que o banco vetorial (Qdrant) e o provedor de embedding (Gemini ou BGE-m3 local) possam ser trocados sem alterar os agentes de competência.
- **Chamada direta à API do Gemini via `httpx`:** em vez de um SDK oficial, o adapter de correção faz requisições HTTP diretas, reduzindo dependências e dando controle total sobre timeout, tratamento de erro e parsing da resposta.

### Front-end: App Router e camadas de serviço

O front-end segue as convenções do **Next.js App Router**:

- **`src/app/`** - páginas e layouts organizados por grupos de rotas: `(public)` (login, cadastro, magic-link) e `(private)` (áreas de aluno, professor, funcionário e ex-aluno), cada uma protegida por `RouteGuard` de acordo com o papel do usuário.
- **`src/components/`** - componentes reutilizáveis em múltiplos contextos, sempre no padrão `NomeComponente/index.tsx`.
- **`src/_components/`** - componentes internos, restritos a um contexto específico (ex.: uma página).
- **`src/lib/`** - instância única do Axios (`axios.ts`) e um serviço por domínio (`essay-service.ts`, `theme-service.ts`, `user-service.ts` etc.), concentrando toda a integração com a API.
- **`src/hooks/`** e **`src/providers/`** - hooks customizados e contexto de autenticação (`auth-provider.tsx`) compartilhado pela aplicação.
- **`src/config/`** - navegação por papel de usuário e mapeamento de roles entre front e back-end.

### Diagramas do Sistema

Para melhor visualização e entendimento da estrutura do sistema, os principais diagramas de modelagem estão disponíveis abaixo.

|                                       Diagrama de Casos de Uso                                       |                                      Modelo de Dados Lógico                                       |
| :----------------------------------------------------------------------------------------------------: | :-----------------------------------------------------------------------------------------------: |
| <img src="docs/use-case-diagram.png" alt="Diagrama de Casos de Uso do RedaNubo" width="400px"> | <img src="docs/logical-data-model.png" alt="Modelo de Dados Lógico do RedaNubo" width="400px"> |

|                                    Modelo de Entidade-Relacionamento (DER)                                    |
| :-------------------------------------------------------------------------------------------------------: |
| <img src="docs/entity-relationship-model.jpg" alt="Modelo de Entidade-Relacionamento do RedaNubo" width="820px"> |

---

## 🔧 Instalação e Execução

### Pré-requisitos

- **Python 3.12+**
- **Node.js 20 LTS** (ou superior) e **npm**
- **Docker Desktop** (ou Docker Engine + Compose) - para PostgreSQL, RabbitMQ e Qdrant locais
- **Git**

### 🔑 Variáveis de Ambiente

#### Back-end (FastAPI)

Copie `server/.env.example` para `server/.env` e preencha os valores. Tabela completa (`app/core/config.py`):

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `DB_USER` | - | Usuário do PostgreSQL |
| `DB_PASSWORD` | - | Senha do PostgreSQL |
| `DB_HOST` | - | Host do PostgreSQL (`localhost` local / host da NeonDB em produção) |
| `DB_PORT` | `5432` | Porta do PostgreSQL (`5434` ao usar o `docker-compose.yml` local) |
| `DB_NAME` | - | Nome do banco de dados |
| `SECRET_KEY` | - | Chave secreta usada para assinar os tokens JWT |
| `ALGORITHM` | `HS256` | Algoritmo de assinatura do JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `120` | Tempo de expiração do access token |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` | Origens permitidas pelo CORS (separadas por vírgula) |
| `CLOUDINARY_CLOUD_NAME` | - | Nome da conta Cloudinary (upload de fotos) |
| `CLOUDINARY_API_KEY` | - | Chave de API do Cloudinary |
| `CLOUDINARY_API_SECRET` | - | Segredo de API do Cloudinary |
| `GEMINI_API_KEY` | - | Chave da API do Google Gemini |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Modelo Gemini usado na correção e na transcrição |
| `GEMINI_TIMEOUT_SECONDS` | `20` (recomendado `200` em produção) | Timeout das chamadas ao Gemini - valores baixos causam erro 504 em avaliações completas |
| `ENABLE_JUDGE_AGENT` | `true` | Liga/desliga o agente auditor C6 (LLM-as-a-Judge) |
| `JUDGE_MAX_SCORE_DELTA` | `40` | Delta máximo de nota tolerado pelo agente auditor antes de sinalizar inconsistência |
| `USE_MOCK_FALLBACK` | `true` | Ativa o fallback com dados mockados quando a API do Gemini falha |
| `RAG_ENABLED` | `false` | Liga/desliga a calibragem por RAG |
| `RAG_TOP_K` | `3` | Número de redações de referência recuperadas por avaliação |
| `RAG_SCORE_FLOOR` | `0.5` | Similaridade mínima (cosseno) para injetar uma referência |
| `RAG_JUSTIFICATION_CHAR_LIMIT` | `600` | Truncamento de cada justificativa de referência no prompt |
| `RAG_EMBEDDING_PROVIDER` | `gemini` | Provedor de embeddings (`gemini` ou `bge-m3` local) |
| `RAG_EMBEDDING_MODEL` | `text-embedding-004` | Modelo de embedding utilizado |
| `RAG_VECTOR_STORE` | `qdrant` | Implementação de banco vetorial utilizada |
| `QDRANT_HOST` / `QDRANT_PORT` | `localhost` / `6333` | Conexão com o Qdrant local |
| `QDRANT_URL` / `QDRANT_API_KEY` | - | Conexão com o Qdrant Cloud (produção) |
| `QDRANT_COLLECTION` | `redacoes_referencia` | Nome da coleção vetorial |
| `RABBITMQ_HOST` | `localhost` | Host do broker RabbitMQ |
| `RABBITMQ_PORT` | `5672` | Porta AMQP (`5673` ao usar o `docker-compose.yml` local) |
| `RABBITMQ_USER` | `guest` | Usuário de autenticação do RabbitMQ |
| `RABBITMQ_PASSWORD` | `guest` | Senha de autenticação do RabbitMQ |
| `RABBITMQ_VHOST` | `/` | Virtual host (no CloudAMQP free tier, é igual ao `RABBITMQ_USER`) |
| `CORRECTION_QUEUE` | `essay_corrections` | Nome da fila de correções |
| `SMTP_HOST` | `smtp.gmail.com` | Host SMTP para envio de e-mail em desenvolvimento |
| `SMTP_PORT` | `587` | Porta SMTP |
| `SMTP_USER` / `SMTP_PASSWORD` | - | Credenciais Gmail (com Senha de Aplicativo) para desenvolvimento local |
| `BREVO_API_KEY` | - | Chave da API da Brevo, usada no lugar do SMTP em produção |
| `USD_TO_BRL` | `5.0` | Câmbio usado na estimativa de custo de IA |
| `COST_ESTIMATE_WINDOW_SIZE` | `50` | Janela de correções recentes usada na estimativa de custo |

#### Front-end (Next.js)

Copie `client/.env.example` para `client/.env` e ajuste conforme o ambiente:

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8001` | URL base da API do back-end |

Em produção (Vercel), essa variável aponta para a API hospedada no Render (`https://redanubo-api.onrender.com`).

### 📦 Instalação de Dependências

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
python -m pip install -r requirements-dev.txt   # ferramentas de desenvolvimento (Ruff, pytest)
```

> Para rodar a camada de RAG com embeddings locais (`RAG_EMBEDDING_PROVIDER=bge-m3`), instale também `requirements-rag.txt`. Com o provedor padrão (`gemini`), essa etapa é dispensável - evita instalar `sentence-transformers`/`torch` (~2GB).

### 💾 Banco de Dados, Fila e Busca Vetorial

O `server/docker-compose.yml` sobe os três serviços de infraestrutura usados em desenvolvimento local:

```bash
cd server
docker compose up -d
```

| Serviço | Container | Porta(s) | Uso |
| --- | --- | --- | --- |
| PostgreSQL | `postgres-reda-nubo` | `5434` (host) → `5432` | Banco de dados principal |
| RabbitMQ | `rabbitmq-reda-nubo` | `5673` (AMQP) e `15673` (painel web) | Fila de correções assíncronas |
| Qdrant | `qdrant-reda-nubo` | `6333` (HTTP) e `6334` (gRPC) | Banco vetorial da RAG (opcional) |

O painel de gerenciamento do RabbitMQ fica disponível em [http://localhost:15673](http://localhost:15673) (usuário/senha padrão: `guest`/`guest`).

Com os containers no ar, rode as migrações e, opcionalmente, popule o banco com dados de exemplo:

```bash
alembic upgrade head
python seed.py   # idempotente: pode ser executado quantas vezes quiser
```

### ⚡ Como Executar a Aplicação

> **Atenção:** o worker de correções também é iniciado automaticamente em uma thread interna quando a API sobe (`app/main.py`), então rodar apenas o Terminal 1 já é suficiente para testar o fluxo completo localmente. Ainda assim, para espelhar fielmente a topologia de produção - onde API e worker são processos/serviços independentes - recomenda-se rodar o worker também em um terminal separado (Terminal 2).

**Terminal 1 - Back-end (FastAPI):**

```bash
cd server
uvicorn app.main:app --reload --port 8001
```

A API fica disponível em [http://localhost:8001](http://localhost:8001), com documentação interativa em [http://localhost:8001/docs](http://localhost:8001/docs).

**Terminal 2 - Worker de correções (opcional, recomendado):**

```bash
cd server
python -m app.worker
```

**Terminal 3 - Front-end (Next.js):**

```bash
cd client
npm run dev
```

O front-end fica disponível em [http://localhost:3000](http://localhost:3000).

---

## 🚀 Deploy

A aplicação está publicada em produção usando exclusivamente **ferramentas gratuitas**, escolhidas para viabilizar os primeiros testes da plataforma durante o desenvolvimento acadêmico. Posteriormente, a equipe da **Nubo Educação** pretende integrar o RedaNubo diretamente à infraestrutura já existente da própria plataforma da ONG.

| Camada | Provedor | Detalhes |
| --- | --- | --- |
| **Front-end** | [Vercel](https://vercel.com) | Deploy automático a cada push na branch `main`, com cabeçalhos de segurança e regras de cache/redirect definidos em `client/vercel.json`. |
| **API e Worker** | [Render](https://render.com) | Dois serviços definidos em `server/render.yaml`, compartilhando o mesmo código-fonte: `redanubo-api` (plano free, roda `uvicorn`) e `redanubo-worker` (plano starter, roda `python -m app.worker` consumindo a fila de correções). |
| **Banco de dados** | [NeonDB](https://neon.tech) | PostgreSQL gerenciado, plano gratuito. |
| **Fila de mensageria** | [CloudAMQP](https://www.cloudamqp.com) | RabbitMQ gerenciado, plano gratuito "Little Lemur". |
| **Busca vetorial (RAG)** | [Qdrant Cloud](https://cloud.qdrant.io) | Plano gratuito, usado para a calibragem opcional dos agentes. |
| **E-mail transacional** | [Brevo](https://www.brevo.com) | Usado em produção no lugar do SMTP, pois o plano gratuito do Render bloqueia a porta SMTP tradicional. |

Todas as credenciais de produção são configuradas diretamente no painel do Render - o arquivo `render.yaml` apenas declara quais variáveis existem (`sync: false` indica que o valor é preenchido manualmente, nunca commitado no repositório).

Como o plano gratuito do Render "adormece" a API após um período de inatividade, um workflow do **GitHub Actions** (`.github/workflows/keep-alive.yml`) faz um ping em `/health` a cada 5 minutos para manter o serviço ativo.

---

## 📂 Estrutura de Pastas

```
.
├── .github/
│   └── workflows/
│       └── keep-alive.yml        # Ping periódico para manter a API do Render ativa
├── docs/                          # Diagramas de modelagem (DER, modelo lógico, casos de uso)
│
├── client/                        # Front-end (Next.js)
│   ├── .env.example
│   ├── vercel.json                # Configuração de deploy na Vercel (headers, cache, redirects)
│   ├── package.json
│   └── src/
│       ├── app/
│       │   ├── (public)/          # login, cadastro, magic-link
│       │   └── (private)/         # aluno, professor, funcionario, ex-aluno
│       ├── components/            # Componentes reutilizáveis (NomeComponente/index.tsx)
│       ├── config/                # Navegação e mapeamento de roles por perfil de usuário
│       ├── hooks/                 # Hooks customizados
│       ├── lib/                   # Instância do Axios + serviços de integração com a API
│       ├── providers/             # Contexto de autenticação
│       ├── types/                 # Tipos TypeScript compartilhados
│       └── utils/                 # Funções utilitárias
│
└── server/                        # Back-end (FastAPI)
    ├── .env.example
    ├── render.yaml                 # Configuração de deploy no Render (API + Worker)
    ├── docker-compose.yml          # PostgreSQL + RabbitMQ + Qdrant (ambiente local)
    ├── requirements.txt / requirements-dev.txt / requirements-rag.txt
    ├── seed.py                     # Popula o banco com dados de exemplo (idempotente)
    ├── alembic/                    # Migrações do banco de dados
    ├── scripts/                    # Utilitários de manutenção (ingestão RAG, benchmark de correção, sync de prompts)
    └── app/
        ├── main.py                 # Entrada da API (inicia também o worker em background)
        ├── worker.py                # Consumer da fila RabbitMQ (processo standalone)
        ├── api/routes/              # Endpoints HTTP por domínio
        ├── services/                # Regras de negócio e orquestração dos casos de uso
        ├── repositories/            # Acesso a dados via SQLAlchemy
        ├── schemas/                 # Contratos de request/response (Pydantic)
        ├── models/                  # Entidades do banco de dados
        ├── adapters/
        │   ├── competency/          # Agentes C1–C5 + agente auditor C6
        │   ├── correction/          # Integração com o Gemini (correção geral)
        │   ├── transcription/       # Integração com o Gemini Vision
        │   └── mock/                # Dados mockados de fallback
        ├── rag/
        │   ├── embeddings/          # Implementações de EmbeddingProvider
        │   └── vectorstores/        # Implementações de VectorStore (Qdrant)
        ├── core/                    # Configurações, JWT, e-mail e conexão com RabbitMQ
        ├── handlers/ / exceptions/  # Tratamento centralizado de erros
        ├── db/                      # Sessão e registro de modelos SQLAlchemy
        ├── templates/email/         # Templates de e-mail em Handlebars
        └── utils/                   # Funções utilitárias
```

---

## 🧪 Qualidade de Código

- **Back-end:** o padrão de formatação e lint é garantido pelo **Ruff**, configurado em `server/pyproject.toml` (line length 88, regras `E`, `F`, `I`, `B`, `UP`, aspas simples). Para formatar e corrigir tudo:
  ```bash
  cd server
  ./venv/bin/ruff format .
  ./venv/bin/ruff check . --fix
  ```
  As dependências de desenvolvimento (`requirements-dev.txt`) também incluem `pytest` e `pytest-mock`, disponíveis para a criação de testes automatizados da API.
- **Front-end:** o padrão de código é garantido por **ESLint** e **Prettier** (com `prettier-plugin-tailwindcss`, que ordena classes Tailwind automaticamente):
  ```bash
  cd client
  npm run lint
  npm run format
  ```

---

## 🔗 Documentações e Referências

- **Framework/Biblioteca (Front-end):** [Documentação Oficial do Next.js](https://nextjs.org/docs) e [React](https://react.dev/reference/react)
- **Estilização:** [Tailwind CSS](https://tailwindcss.com/docs) e [shadcn/ui](https://ui.shadcn.com/)
- **Framework (Back-end):** [Documentação Oficial do FastAPI](https://fastapi.tiangolo.com/)
- **ORM e migrações:** [SQLAlchemy](https://docs.sqlalchemy.org/) e [Alembic](https://alembic.sqlalchemy.org/)
- **Mensageria:** [RabbitMQ](https://www.rabbitmq.com/docs)
- **Busca vetorial:** [Qdrant](https://qdrant.tech/documentation/)
- **IA:** [Google Gemini API](https://ai.google.dev/gemini-api/docs)
- **Deploy:** [Vercel](https://vercel.com/docs), [Render](https://render.com/docs), [NeonDB](https://neon.tech/docs), [CloudAMQP](https://www.cloudamqp.com/docs/index.html)
- **Guia de Estilo:** [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)

---

## 👥 Autores

### Autor

| 👤 Nome | 🖼️ Foto | :octocat: GitHub | 💼 LinkedIn | 📤 Gmail |
| ------- | -------- | ---------------- | ----------- | -------- |
| Artur Bomtempo Colen | <div align="center"><img src="https://avatars.githubusercontent.com/u/96635074?v=4" width="70" alt="Artur Bomtempo Colen"></div> | <div align="center"><a href="https://github.com/arturbomtempo-dev"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> | <div align="center"><a href="https://www.linkedin.com/in/artur-bomtempo/"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/linkedin.png" width="50" alt="LinkedIn"></a></div> | <div align="center"><a href="mailto:arturbcolen@gmail.com"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/gmail.png" width="60" alt="Gmail"></a></div> |

### Colaboradores

O RedaNubo foi construído como um projeto em equipe. Estes são os estudantes que o desenvolveram junto com o autor.

| 👤 Nome | 🖼️ Foto | :octocat: GitHub | 💼 LinkedIn |
| ------- | -------- | ---------------- | ----------- |
| Eduarda Vieira Gonçalves | <div align="center"><img src="https://avatars.githubusercontent.com/u/159597766?v=4" width="70" alt="Eduarda Vieira Gonçalves"></div> | <div align="center"><a href="https://github.com/eduardavieira-dev"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> | <div align="center"><a href="https://www.linkedin.com/in/eduarda-vieira-gon%C3%A7alves-01a584297/"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/linkedin.png" width="50" alt="LinkedIn"></a></div> |
| Eric Gregório Leal | <div align="center"><img src="https://avatars.githubusercontent.com/u/181984841?v=4" width="70" alt="Eric Gregório Leal"></div> | <div align="center"><a href="https://github.com/Eric-Leal"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> | <div align="center"><a href="https://www.linkedin.com/in/ericgleal/"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/linkedin.png" width="50" alt="LinkedIn"></a></div> |
| Giuliano Libanio Beghini Percope | <div align="center"><img src="https://avatars.githubusercontent.com/u/112990487?v=4" width="70" alt="Giuliano Libanio Beghini Percope"></div> | <div align="center"><a href="https://github.com/GiulianoLBP"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> | <div align="center"><a href="https://www.linkedin.com/in/giuliano-lb-percope/"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/linkedin.png" width="50" alt="LinkedIn"></a></div> |
| Laura Campos Pontara Lopes | <div align="center"><img src="https://avatars.githubusercontent.com/u/179180583?v=4" width="70" alt="Laura Campos Pontara Lopes"></div> | <div align="center"><a href="https://github.com/LauraPontara"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/github.png" width="50" alt="GitHub"></a></div> | <div align="center"><a href="https://www.linkedin.com/in/laura-pontara/"><img src="https://arturbomtempo-dev.github.io/arturbomtempo-cdn/assets/icons/linkedin.png" width="50" alt="LinkedIn"></a></div> |

---

## 🤝 Contribuição

Contribuições são bem-vindas. Em resumo:

1. Faça um `fork` do projeto.
2. Crie uma branch para sua feature (`git checkout -b feature/minha-feature`).
3. Commit suas mudanças (`git commit -m 'feat: adiciona nova funcionalidade X'`), seguindo o padrão [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
4. Faça o `push` para a branch (`git push origin feature/minha-feature`).
5. Abra um **Pull Request**.

Antes de abri-lo, rode o `ruff` no back-end e o `lint` e o `format` no front-end, conforme descrito em [Qualidade de Código](#-qualidade-de-código).

---

## 🙏 Agradecimentos

O RedaNubo começou como um projeto em equipe da disciplina Trabalho Interdisciplinar IV, do curso de Engenharia de Software da PUC Minas, e este repositório não existiria sem as pessoas e instituições envolvidas:

- **A equipe:** os [colaboradores](#colaboradores) que projetaram, desenvolveram e testaram o projeto junto com o autor.
- [**Nubo Educação**](https://nuboeducacao.org.br/): por todo o apoio, confiança e parceria durante o desenvolvimento, abrindo as portas de sua operação real para que o projeto nascesse com propósito e impacto genuínos na vida de milhares de alunos.
- [**Engenharia de Software da PUC Minas**](https://www.pucminas.br/): pelo apoio institucional, pela estrutura acadêmica e pelo fomento à inovação e às boas práticas de engenharia ao longo da disciplina.
- **Comunidades open source:** os mantenedores de Next.js, FastAPI, SQLAlchemy, RabbitMQ, Qdrant e das muitas bibliotecas que tornam possível um projeto como este em planos gratuitos.

---

## 📄 Licença

Este projeto está distribuído sob a licença **[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)**.
