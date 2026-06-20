# Correção de Redação - Arquitetura Multi-Agente

## Visão geral

A correção de redação do RedaNubo utiliza uma **arquitetura multi-agente em cascata**. Em vez de um único agente de IA, existem **6 agentes no fluxo**: 5 agentes de competência (C1-C5) + 1 agente auditor final (C6, LLM-as-a-Judge):

| Agente | Competência                         | Descrição                                                |
| ------ | ----------------------------------- | -------------------------------------------------------- |
| C1     | Norma padrão da língua escrita      | Domínio da norma culta                                   |
| C2     | Compreensão da proposta             | Entendimento do tema e gênero dissertativo-argumentativo |
| C3     | Seleção e organização de argumentos | Qualidade argumentativa e informatividade                |
| C4     | Coesão e mecanismos linguísticos    | Uso de conectivos e elementos coesivos                   |
| C5     | Proposta de intervenção             | Solução detalhada e viável para o problema               |
| C6     | LLM-as-a-Judge                      | Auditoria final de consistência antes da nota final      |

Cada agente é executado de forma **independente e sequencial (cascata)**: C2 (prioridade) → C1 → C3 → C4 → C5 → C6 (Judge). Isso permite maior performance, prompts especializados por competência e uma auditoria final de qualidade.

## Estado atual

- **C1 implementado**: avalia a competência 1 via Gemini com prompt versionado no banco.
- **C2 implementado**: avalia a competência 2 (compreensão da proposta, tipo textual e repertório sociocultural) via Gemini. **Regra de anulação**: se C2 atribui nota 0, toda a redação é anulada e as demais competências recebem 0 automaticamente.
- **C3 implementado**: avalia a competência 3 via Gemini com calibração dupla.
- **C4 implementado**: avalia a competência 4 via Gemini com prompt versionado no banco.
- **C5 implementado**: avalia a competência 5 via Gemini e aplica calibração interna.
- **C6 implementado**: executa o padrão **LLM-as-a-Judge** depois do C5 e antes da nota final.
- A rota geral `/corrections/essay` continua funcional (correção bruta via Gemini + cascata completa).
- As rotas individuais por competência estão disponíveis.
- A **rota de transcrição `/transcription`** está totalmente implementada com pipeline multimodal (Gemini Vision + EasyOCR com fallback).

> Para detalhes da transcrição, consulte [docs/TRANSCRICAO.md](TRANSCRICAO.md).

### Regra de anulação (C2 → todas)

Conforme as regras oficiais do ENEM, a Competência 2 é avaliada com **prioridade** na cascata. Se o agente C2 atribui nota **0** (fuga total ao tema, tipo textual não dissertativo-argumentativo, texto em branco ou cópia integral dos textos motivadores), **toda a redação é anulada**:

- Todas as demais competências (C1, C3, C4, C5) recebem `score: 0` e `status: nullified_by_c2`.
- A nota final é 0.
- Isso ocorre automaticamente tanto na rota `/corrections/competency/full` quanto na `/corrections/essay`.
- A rota individual `POST /corrections/competency/c2` avalia apenas a C2 isoladamente (sem acionar a anulação das demais). A anulação só se aplica nas rotas de cascata (`/full` e `/essay`).

### Ordem de execução na cascata

A cascata de correção executa na seguinte ordem: **C2 (prioridade) → C1 → C3 → C4 → C5 → C6 (Judge)**. Os resultados de competência continuam sendo retornados na ordem canônica: C1, C2, C3, C4, C5.

## Correção assíncrona com RabbitMQ

A partir da implementação atual, a correção das redações **não é mais feita pelo frontend**. O fluxo agora é:

```
Aluno submete redação (PATCH /essays/{id}/submit)
  └─→ Backend muda status para UNDER_REVIEW
  └─→ Backend publica mensagem na fila "essay_corrections" do RabbitMQ
  └─→ Frontend redireciona para tela de sucesso (sem esperar IA)

Worker (python -m app.worker)
  └─→ Consome mensagem da fila
  └─→ Executa cascata completa (C2 → C1 → C3 → C4 → C5 → C6)
  └─→ Persiste notas em essay_corrections + competency_scores
  └─→ Muda status da redação para CORRECTED

Funcionário libera resultado (quando todas as redações do tema estão CORRECTED)
  └─→ Aluno acessa tela de resultados e vê as notas
```

### Por que RabbitMQ?

O fluxo anterior fazia o frontend chamar a IA 5 vezes em sequência (uma por competência), sobrecarregando o servidor e causando problemas de rate limit na API do Gemini. Com o RabbitMQ:

- As correções são processadas **uma por vez**, sem sobrecarga
- O aluno não precisa esperar a IA terminar (experiência instantânea)
- Se a IA falhar, a mensagem volta para a fila e é reprocessada
- Escala facilmente: basta rodar mais instâncias do worker

### Arquivos envolvidos

| Arquivo                | Responsabilidade                                                                                     |
| ---------------------- | ---------------------------------------------------------------------------------------------------- |
| `app/core/rabbitmq.py` | Conexão com RabbitMQ e função `publish_correction_task()`                                            |
| `app/worker.py`        | Processo consumer que roda separado da API                                                           |
| `app/core/config.py`   | Variáveis `rabbitmq_host`, `rabbitmq_port`, `rabbitmq_user`, `rabbitmq_password`, `correction_queue` |
| `docker-compose.yml`   | Container `rabbitmq-reda-nubo` com painel de gerenciamento                                           |

### Variáveis de ambiente do RabbitMQ

| Variável            | Padrão              | Descrição                 |
| ------------------- | ------------------- | ------------------------- |
| `RABBITMQ_HOST`     | `localhost`         | Host do broker RabbitMQ   |
| `RABBITMQ_PORT`     | `5673`              | Porta AMQP                |
| `RABBITMQ_USER`     | `guest`             | Usuário de autenticação   |
| `RABBITMQ_PASSWORD` | `guest`             | Senha de autenticação     |
| `CORRECTION_QUEUE`  | `essay_corrections` | Nome da fila de correções |

### Como rodar o worker

```bash
# Em um terminal separado, com o venv ativado:
python -m app.worker
```

O worker fica escutando a fila indefinidamente. Para parar, pressione `Ctrl+C`.

## Mock fallback para desenvolvimento local

Para permitir testes completos do fluxo sem consumir tokens da API do Gemini (plano gratuito com limite baixo), o sistema possui um mecanismo de **fallback transparente com dados mockados**.

### Como funciona

1. O sistema **tenta usar a API real** (Gemini Vision para transcrição, Gemini para cada competência).
2. Se a API **falhar** (chave inválida, quota excedida, timeout, erro 502, etc.), o erro é interceptado **antes de chegar ao usuário**.
3. Uma resposta mock pré-definida é retornada no lugar, simulando uma correção real.
4. O fallback na correção é **tudo ou nada**: se **qualquer** competência falhar durante a cascata (`evaluate_all`), **todas as 5 competências** usam dados mockados. Isso garante consistência — não há mix de notas reais e mockadas numa mesma correção.
5. A transcrição tem fallback independente: se a transcrição via Gemini Vision falhar, retorna a transcrição mockada sem afetar a correção.
6. Para o usuário, o fluxo é **transparente** — ele vê a transcrição e as notas normalmente.

### Ativando/desativando

No arquivo `.env`, adicione:

```env
USE_MOCK_FALLBACK=true   # Ativa o fallback (padrão: true)
USE_MOCK_FALLBACK=false  # Desativa — erros da API chegam ao usuário normalmente
```

### O que é mockado

| Componente   | Comportamento com fallback                                            |
| ------------ | --------------------------------------------------------------------- |
| Transcrição  | Retorna redação pré-definida sobre o filme "Lindinhas" (independente) |
| C1 (160/200) | Domínio da norma culta com falhas pontuais                            |
| C2 (200/200) | Excelente compreensão do tema com repertório legitimado               |
| C3 (160/200) | Argumentação bem estruturada com pequenas lacunas                     |
| C4 (160/200) | Uso eficiente de conectores com leve repetição                        |
| C5 (200/200) | Proposta de intervenção completa com os 5 elementos                   |
| **Total**    | **880/1000**                                                          |

> **Importante:** na correção completa (cascata via `evaluate_all` / worker), se **qualquer** competência falhar na API, **todas as 5** usam mock. Nas rotas individuais (`/corrections/competency/c1` etc.), o fallback é por competência isolada.

Os dados mockados estão centralizados em `app/adapters/mock/fallback_data.py`.

### Arquivos envolvidos

| Arquivo                                 | Responsabilidade                                 |
| --------------------------------------- | ------------------------------------------------ |
| `app/adapters/mock/fallback_data.py`    | Transcrição e notas/comentários mockados (C1–C5) |
| `app/core/config.py`                    | Flag `use_mock_fallback` (default `true`)        |
| `app/services/transcription_service.py` | Fallback na transcrição                          |
| `app/services/competency_service.py`    | Fallback por agente de competência               |

### Fluxo completo de teste local

```
1. Suba o PostgreSQL e RabbitMQ: docker compose up -d
2. Rode as migrations: alembic upgrade head
3. Rode a seed: python seed.py
4. Configure USE_MOCK_FALLBACK=true no .env (ou omita — é o padrão)
5. Suba o servidor: uvicorn app.main:app --reload
6. Suba o worker: python -m app.worker
7. Suba o frontend: npm run dev
8. Faça login como aluno (aluno@redanubo.com / Senha@123)
9. Envie uma foto qualquer de redação
   → Transcrição retorna o mock (se API falhar)
   → Aluno revisa e confirma
   → Redação entra na fila
   → Worker corrige com mock (se API falhar)
   → Funcionário libera resultados
   → Aluno vê notas e comentários
```

> **Dica:** nos logs do servidor e do worker, mensagens com `mock_fallback` indicam que o fallback foi acionado. Quando a API estiver funcionando, o provider exibido será `gemini` em vez de `mock_fallback`.

## Variáveis de ambiente

Use o arquivo `.env.example` como referência e preencha no `.env`:

- `GEMINI_API_KEY`
- `GEMINI_MODEL` (padrão: `gemini-2.5-flash`)
- `GEMINI_TIMEOUT_SECONDS` (padrão: `200`)
- `ENABLE_JUDGE_AGENT` (padrão: `true`)
- `JUDGE_MAX_SCORE_DELTA` (padrão: `40`)

> **Atenção ao timeout:** o valor padrão foi aumentado para `200` segundos. O modelo `gemini-2.5-flash` realiza raciocínio mais profundo e, com prompts longos (rubrica completa da competência + textos motivadores + redação), pode levar entre 30 e 90 segundos para responder. Valores abaixo de 60 segundos causam erros 504 em avaliações completas.

## Preço por token e estimativa de custo

Cada chamada do Gemini retorna `usageMetadata.{promptTokenCount, candidatesTokenCount}`. Esses valores são persistidos em `ai_token_usage` pelos agentes C1–C5 e pela transcrição, por `CompetencyService.evaluate_all` (gravação best-effort: falhas de telemetria nunca abortam a correção).

A tabela `ai_model_pricing` armazena `input_price_per_million_tokens` e `output_price_per_million_tokens` em USD, atualizadas pelo funcionário via modal em `/funcionario/gestao-de-prompts`. As rotas em `/config/precos-modelos/*` (staff-only) cobrem listagem, upsert e a estimativa de custo (`GET /config/precos-modelos/estimativa/{model_name}`), calculada como `(avg_input * input_price + avg_output * output_price) / 1_000_000 * USD_TO_BRL` sobre as últimas `COST_ESTIMATE_WINDOW_SIZE` corrigidas do modelo (default 50). O câmbio `USD_TO_BRL` é configurável via env (default 5.0).

## Endpoints

### Correção geral (nota final)

- Método: `POST`
- URL: `/corrections/essay`
- Body: `application/json`
- Descrição: Executa a correção geral via Gemini + cascata com C1-C5 e auditoria final C6. Retorna nota final agregada.

### Competências individuais

Cada competência possui sua própria rota:

| Método | URL                            | Descrição                                 |
| ------ | ------------------------------ | ----------------------------------------- |
| `POST` | `/corrections/competency/c1`   | Avalia competência 1                      |
| `POST` | `/corrections/competency/c2`   | Avalia competência 2                      |
| `POST` | `/corrections/competency/c3`   | Avalia competência 3                      |
| `POST` | `/corrections/competency/c4`   | Avalia competência 4                      |
| `POST` | `/corrections/competency/c5`   | Avalia competência 5                      |
| `POST` | `/corrections/competency/full` | Avalia todas as 5 competências em cascata |

## Banco de dados e RabbitMQ com Docker

### Subir os serviços

```bash
docker compose up -d
```

Isso sobe dois containers:

- **postgres-reda-nubo** na porta `5434` (configurável via `DB_PORT` no `.env`)
- **rabbitmq-reda-nubo** na porta `5673` (AMQP) e `15673` (painel web de gerenciamento)

### Executar as migrations

Com o container rodando, dentro da pasta `Codigo/server` com o venv ativado:

```bash
# Windows
.\venv\Scripts\alembic.exe upgrade head

# Linux/macOS
./venv/bin/alembic upgrade head
```

Para verificar o estado atual das migrations:

```bash
# Windows
.\venv\Scripts\alembic.exe current

# Linux/macOS
./venv/bin/alembic current
```

### Executar a seed

A seed é idempotente (usa UUIDs fixos e verifica existência antes de inserir). Pode ser executada quantas vezes quiser sem duplicar dados.

```bash
# Windows
.\venv\Scripts\python.exe seed.py

# Linux/macOS
./venv/bin/python seed.py
```

Dados inseridos pela seed:

| Entidade         | UUID fixo                              | Dado                                         |
| ---------------- | -------------------------------------- | -------------------------------------------- |
| Axis             | `11111111-0000-0000-0000-000000000001` | Tecnologia e Inovação                        |
| Theme            | `22222222-0000-0000-0000-000000000001` | IA na sociedade contemporânea                |
| User (aluno)     | `33333333-0000-0000-0000-000000000001` | aluno@redanubo.com / Senha@123               |
| User (professor) | `33333333-0000-0000-0000-000000000002` | professor@redanubo.com / Senha@123           |
| Essay            | `44444444-0000-0000-0000-000000000001` | Redação de exemplo vinculada ao aluno e tema |
| Prompt C1        | `55555555-0000-0000-0000-000000000001` | Rubrica completa C1 (0/40/80/120/160/200)    |

### Acessar o banco pelo VS Code

O PostgreSQL não tem interface web nativa. A forma mais simples para quem usa VS Code é instalar a extensão **Database Client** (`cweijan.vscode-database-client2`) ou **SQLTools** com o driver PostgreSQL.

Configuração de conexão:

| Campo        | Valor          |
| ------------ | -------------- |
| **Host**     | `localhost`    |
| **Port**     | `5434`         |
| **Database** | `reda-nubo-db` |
| **User**     | `admin`        |
| **Password** | `admin`        |

Alternativamente, use qualquer cliente desktop como **DBeaver**, **TablePlus** ou **pgAdmin** com os mesmos dados acima.

---

## Entrada aceita no body (competências e correção geral)

Você pode enviar o texto usando qualquer uma das duas chaves abaixo:

- `essay_text` (padrão do contrato)
- `text` (alias de compatibilidade)

Campos:

- `essay_text` ou `text` (obrigatório): texto da redação
- `theme` (opcional): tema da redação

## Validação mínima atual

Antes de chamar os agentes, o backend valida:

- mínimo de 80 caracteres úteis no texto;
- mínimo de 15 palavras;
- limite máximo de 8000 caracteres.

Se a validação falhar, a API responde no padrão já centralizado de erros da aplicação.

## Payload de exemplo

```json
{
  "essay_text": "A educação no Brasil é fundamental para reduzir desigualdades sociais e ampliar oportunidades. Entretanto, ainda existem barreiras de acesso, evasão escolar e baixa qualidade em parte da rede pública. Para enfrentar esse cenário, é necessário investir na formação continuada de professores, na infraestrutura das escolas e em políticas de permanência estudantil. Além disso, a integração entre família, escola e comunidade fortalece o processo de aprendizagem e contribui para o desenvolvimento crítico dos estudantes.",
  "theme": "Desafios da educação no Brasil"
}
```

---

## Agente C1 — Norma padrão da língua escrita

### Endpoint

- **Método:** `POST`
- URL:** `http://localhost:8001/corrections/competency/c1`
- **Content-Type:** `application/json`

### Campos do body

| Campo                | Tipo             | Obrigatório | Descrição                                                         |
| -------------------- | ---------------- | ----------- | ----------------------------------------------------------------- |
| `essay_text`         | string           | ✅          | Texto da redação (80–8000 caracteres, mínimo 15 palavras)         |
| `theme`              | string           | —           | Tema da redação                                                   |
| `motivational_texts` | array de strings | —           | Textos motivadores fornecidos na prova                            |
| `essay_id`           | UUID             | —           | Se informado, o resultado é salvo no banco em `competency_scores` |

### Exemplo 1 — Avaliação usando a redação da seed (salva no banco)

Usa a redação com `essay_id = 44444444-0000-0000-0000-000000000001` já inserida pela seed, junto com os três textos motivadores do tema de IA.

```
POST http://localhost:8001/corrections/competency/c1
```

```json
{
  "essay_text": "Em sua obra \"Ensaio sobre a cegueira\", o escritor português José Saramago descreve uma cidade fictícia, na qual, paulatinamente, por conta de uma epidemia, as pessoas vão ficando cegas. Na trama, o autor usa dessa alegoria para criticar a falta de altruísmo e cooperação no mundo contemporâneo, em que os indivíduos se preocupam cada vez menos com o bem-estar coletivo. Ao transpor a ficção e analisar a atual conjuntura brasileira, percebe-se que a obra exemplifica a realidade vivenciada no país, uma vez que os avanços acerca do uso da inteligência artificial na sociedade contemporânea representam um problema que não recebe a devida atenção no território nacional. Nesse contexto, deve-se analisar como a negligência estatal e o uso excessivo de tecnologias impulsionam tal problemática com o intuito de solucionar e de que forma ela pode ser solucionada.\nDiante desse cenário, nota-se a inoperância governamental como o fator agravante da negligência estatal no Brasil. De acordo com o geógrafo Milton Santos, em seu texto \"As Cidadanias Mutiladas\", a cidadania atinge a plenitude de sua eficácia quando os direitos do corpo social, em sua totalidade, são homogeneamente desfrutados. Todavia, nesse contexto hodierno, a passividade do estado distancia a população menos favorecida dos direitos constitucionalmente garantidos, à medida que com o avanço das tecnologias muitas pessoas acabam perdendo seus empregos. Dessa forma, enquanto a máquina pública negligenciar suas responsabilidades o problema perdurará e os direitos dos cidadãos continuarão a ser mutilados de forma sistemática.\nRessalta-se, ademais, que o uso excessivo das tecnologias potencializa esse cenário. Nesse viés, segundo dados do Instituto Brasileiro de Geografia e Estatística (IBGE), um dos avanços notáveis é a aplicação da inteligência artificial na geração de conteúdos e imagens, com tecnologias como chat GPT e o DALL-E Revolucionando a interação humana e a criação visual. Em decorrência disso, mantém-se o quadro de ausência de ações sociais efetiva no que tange a reversão desse contexto, fragilizando, com isso, a cidadania plena do país.\nDessa forma, é imprescindível combater o uso excessivo de tecnologias, visto que é uma das causas fundamentais do problema. Diante do exposto, denota-se a urgência de propostas governamentais que alterem esse quadro. Portanto, cabe ao Estado, em sua função de promotor do bem-estar social, promover ações e leis mediante ao acesso de poder. Tal ação terá como finalidade controlar o uso de inteligência artificial e promover a solução de tal problemática. Assim, à luz da perspectiva de Saramago, será possível mitigar a cegueira moral que permeia a questão.",
  "theme": "Os avanços acerca do uso da inteligência artificial na sociedade contemporânea",
  "motivational_texts": [
    "O que é Inteligência Artificial?\n\nA inteligência artificial é um ramo das ciências da computação que busca construir mecanismos, físicos ou digitais, que simulem a capacidade humana de pensar e de tomar decisões. Para o criador do termo, John McCarthy, a definição de IA é \"a ciência e engenharia de produzir sistemas inteligentes\".\nEsses sistemas se alimentam basicamente de dados, aprendem com eles e vão se ajustando a cada entrada de novos dados. Com a inteligência artificial, os computadores são treinados para cumprir tarefas específicas — antes feitas por humanos —, ou podem até mesmo tentar achar novas soluções a partir do reconhecimento de um padrão nos dados.",
    "Inteligência Artificial é um tema polêmico\n\nInteligência Artificial é um tema polêmico. Em meio ao desenvolvimento de sistemas capazes de assumir tarefas cada vez mais sofisticadas e de melhorar com a prática, surgem diversas dúvidas. Para o pesquisador Álvaro Machado Dias, da Universidade Federal de São Paulo (Unifesp), sem a vantagem de milhões de anos de evolução, sem emoções nem empatia verdadeiras, as máquinas não serão capazes de pensar como nós.\n\"Daqui a 7 ou 10 anos, teremos uma quantidade de algoritmos suficiente para começarmos a sentir o impacto social da automação no mundo\", diz Álvaro.",
    "De greve dos atores à campanha com Elis Regina\n\nPor muito tempo a inteligência artificial ficou restrita às obras de ficção científica, muitas vezes assumindo função de antagonista. Do computador de bordo HAL 9000 de \"2001: uma odisseia no espaço\" (1968), passando pelos replicantes de \"Blade Runner — O caçador de androides\" (1982) até chegar na criação de um universo artificial em \"Matrix\" (1999), a sétima arte explorou o potencial destrutivo da IA em inúmeras produções. Hoje, a inteligência artificial volta à pauta em Hollywood."
  ],
  "essay_id": "44444444-0000-0000-0000-000000000001"
}
```

### Exemplo 2 — Avaliação sem salvar no banco

Omita `essay_id` para avaliar sem persistir o resultado:

```json
{
  "essay_text": "<texto da redação aqui>",
  "theme": "Os avanços acerca do uso da inteligência artificial na sociedade contemporânea"
}
```

### Resposta esperada (avaliação concluída)

```json
{
  "competency_code": "C1",
  "title": "Norma padrão da língua escrita",
  "score": 120,
  "status": "evaluated",
  "justification": "...",
  "details": ["..."],
  "provider": "gemini",
  "model": "gemini-2.5-flash",
  "competency_score_id": "<uuid>"
}
```

Quando `essay_id` é omitido, `competency_score_id` retorna `null`.

### Scores possíveis (C1)

| Score | Nível                                            |
| ----- | ------------------------------------------------ |
| 200   | Domínio pleno da norma-padrão                    |
| 160   | Bom domínio, alguns desvios pontuais             |
| 120   | Domínio mediano, desvios recorrentes leves       |
| 80    | Domínio insuficiente, desvios frequentes         |
| 40    | Domínio precário, desvios graves e recorrentes   |
| 0     | Ausência de domínio ou fuga total à norma-padrão |

## Exemplo de resposta: competência individual

```json
{
  "competency_code": "C1",
  "title": "Norma padrão da língua escrita",
  "score": null,
  "status": "pending_module",
  "justification": "Módulo de avaliação da competência 1 ainda não implementado.",
  "details": [],
  "provider": null,
  "model": null
}
```

## Exemplo de resposta: correção completa (cascata)

```json
{
  "provider": "multi_agent",
  "model": "cascade_v1",
  "summary": "Correção completa por agentes de competência (base placeholder).",
  "overall_score": null,
  "competency_results": [
    {
      "competency_code": "C1",
      "title": "Norma padrão da língua escrita",
      "score": null,
      "status": "pending_module",
      "justification": "Módulo de avaliação da competência 1 ainda não implementado.",
      "details": [],
      "provider": null,
      "model": null
    },
    {
      "competency_code": "C2",
      "title": "Compreensão da proposta",
      "score": null,
      "status": "pending_module",
      "justification": "Módulo de avaliação da competência 2 ainda não implementado.",
      "details": [],
      "provider": null,
      "model": null
    }
  ]
}
```

## Exemplo de resposta: transcrição

```json
{
  "transcribed_text": "Módulo de transcrição ainda não implementado.",
  "confidence": null,
  "source_type": "image",
  "provider": null,
  "status": "pending_module"
}
```

## Arquitetura e padrão

O fluxo segue camadas, SRP e padrão Adapter:

1. **Rotas** (`app/api/routes/`): recebem request e delegam.
   - `correction_routes.py`: rota geral `/corrections/essay`
   - `competency_routes.py`: rotas individuais `/corrections/competency/c1..c5` e `/corrections/competency/full`
   - `transcription_routes.py`: rota `/transcription` (totalmente implementada)
   - `essay_routes.py`: rotas `/essays` (salvar, editar, submeter redação)
   - `theme_routes.py`: CRUD de temas com eixos e textos motivadores (`/themes`)
   - `axis_routes.py`: CRUD de eixos temáticos (`/axes`)
2. **Serviços** (`app/services/`): orquestram lógica de negócio.
   - `correction_service.py`: correção geral + cascata com auditoria final C6
   - `competency_service.py`: orquestra C1-C5 e aplica o C6 (Judge)
   - `transcription_service.py`: transcrição via Gemini Vision
   - `essay_service.py`: ciclo de vida da redação (salvar → editar → submeter)
   - `theme_service.py`: criação e gestão de temas com eixos e textos motivadores
   - `axis_service.py`: CRUD de eixos temáticos
3. **Adapters/Agentes** (`app/adapters/`):
   - `correction/base.py`: Protocol do provider de correção geral
   - `correction/gemini_adapter.py`: integração com Gemini
   - `competency/base.py`: Protocol do agente de competência
   - `competency/c1_agent.py..c5_agent.py`: 5 agentes de competência
   - `competency/c6_judge_agent.py`: agente auditor LLM-as-a-Judge
   - `transcription/gemini_vision_adapter.py`: Gemini Vision para transcrição de imagens
4. **Schemas** (`app/schemas/`): contratos de entrada/saída.
   - `correction_schema.py`: schemas da correção geral
   - `competency_schema.py`: schemas das competências
   - `transcription_schema.py`: schemas da transcrição

Esse desenho permite:

- Trocar/expandir providers sem quebrar rota ou serviço
- Implementar cada agente de competência independentemente
- Testar cada camada isoladamente
- Adicionar novos providers sem alterar rotas

## Como implementar um agente de competência (futuro)

1. Editar o arquivo do agente correspondente (ex: `app/adapters/competency/c1_agent.py`).
2. Dentro do método `evaluate()`, implementar a lógica de avaliação:
   - Construir prompt especializado para a competência.
   - Chamar o provider de IA (Gemini ou outro).
   - Parsear a resposta e retornar `CompetencyEvaluationResult` com `score` (0-200) e `status: 'evaluated'`.
3. O agente é automaticamente usado pelas rotas e pelo serviço de cascata, sem alterar nenhum outro arquivo.

## Como integrar transcrição + competências

Pipeline completo (transcrição → salvar → editar → corrigir):

1. `POST /transcription` com a imagem → Gemini Vision retorna `transcribed_text`.
2. `POST /essays` com o `transcribed_text` → texto salvo no banco (status `SUBMITTED`), retorna `essay_id`.
3. Front-end exibe o texto para o usuário revisar.
4. (Opcional) `PATCH /essays/{id}/transcription` → usuário corrige erros do OCR.
5. `POST /essays/{id}/submit` → texto bloqueado (status `UNDER_REVIEW`).
6. `POST /corrections/essay` com o texto da redação → sistema avalia as 5 competências em cascata.
7. Resposta final expõe visão geral, notas por competência e rastreabilidade.

> Detalhes das rotas de gerenciamento de redações em [docs/REDACAO.md](REDACAO.md).
