---
name: redacao-enem-preparacao
description: |
  Use esta skill SEMPRE que o usuário enviar um ou mais PDFs de "REDAÇÃO CORRIGIDA" do RedaNubo (cada PDF contém: nome do aluno, tema, a análise da correção competência por competência feita por um corretor humano, a tabela de notas C1–C5 e a foto da redação manuscrita) e pedir para preparar os arquivos de referência da RAG, montar a base de referência, ou transcrever/extrair essas correções. Ative também quando o usuário apontar para uma pasta de PDFs corrigidos (ex.: EssayCorrectionPDF) com esse propósito. A skill extrai o tema, as 5 notas humanas, as 5 justificativas por competência (o texto da análise do corretor) e transcreve a redação manuscrita EXATAMENTE como foi escrita, gerando um arquivo .txt só-RAG por aluno.
---

# Preparação de Referências de Redação ENEM para a RAG

Esta skill transforma PDFs de **redação já corrigida por um humano** em arquivos `.txt` padronizados que alimentam a **base vetorial (RAG)** do sistema de avaliação. Cada `.txt` gerado contém o tema, as notas humanas por competência (C1–C5), a **justificativa textual de cada competência** (o que o corretor escreveu para fundamentar a nota) e a **transcrição literal** da redação manuscrita.

> Diferença em relação à versão antiga desta skill: ela NÃO busca mais textos motivadores. A base de referência da RAG precisa das **justificativas por competência**, não dos textos motivadores. O bloco `TEXTOS_MOTIVADORES` foi substituído por `JUSTIFICATIVA_C1..C5`.

## Entrada esperada

Um ou mais arquivos **PDF**, cada um sendo uma "REDAÇÃO CORRIGIDA" do RedaNubo. A estrutura típica do PDF:

1. **Cabeçalho**: `NOME D@ ALUN@:`, `NÚMERO NUBO:`, `CORRETOR(A):`, `TEMA:`.
2. **Bloco genérico de critérios** (descrição do que cada competência avalia) — isto é _boilerplate_, igual em todo PDF. **NÃO é justificativa.**
3. A frase **"Agora vamos a análise de seu texto competência por competência."** — a partir daqui vem a análise real.
4. **`COMPETÊNCIA 1:` … `COMPETÊNCIA 5:`** — cada seção traz o texto do corretor explicando os acertos/erros e o porquê da nota. **Estas são as justificativas.** Podem vir intercaladas com dicas/coaching ("Técnicas de planejamento sugeridas", "Sugestões de fontes", "Como criar parágrafos…") — esse coaching pode ser mantido junto à justificativa da competência a que pertence, mas ignore blocos claramente genéricos que não comentam o texto do aluno.
5. **`COMENTÁRIO GERAL:`** — comentário final. **Ignore** (não é de uma competência específica).
6. **Tabela `COMPETÊNCIA / CONCEITO`**: 5 linhas + TOTAL. O primeiro número de cada linha é a **nota do aluno**; o segundo (geralmente 200) é o máximo. Mapeamento:
   - `1. Língua Portuguesa` → **C1**
   - `2. Abordagem / gênero` → **C2**
   - `3. Defesa / coerência` → **C3**
   - `4. Coesão e articulação` → **C4**
   - `5. Proposta de intervenção` → **C5**
7. **Última página**: a foto da **folha de redação manuscrita**.

> As notas humanas podem **não** ser múltiplos de 40 (ex.: C2 = 140). Isso é normal — registre o valor exatamente como está na tabela, sem "arredondar" para a grade do ENEM.

## Passos a executar

Faça em uma única passada; não pergunte a cada etapa.

### Passo 1 — Ler o PDF

Visualize/leia o PDF (Claude lê PDFs nativamente, incluindo a imagem da última página).

### Passo 2 — Extrair tema e notas

- **TEMA**: o texto após `TEMA:` no cabeçalho. Se vier com prefixo "Tema N -", pode mantê-lo; o sistema normaliza isso ao indexar.
- **Notas C1–C5**: leia a tabela `COMPETÊNCIA / CONCEITO` (a primeira coluna numérica de cada linha). Calcule o total como a soma das cinco (ou use o `TOTAL` da tabela se presente — eles devem bater).

**Guarda crítica:** se você não conseguir ler a tabela de notas com segurança, **NÃO gere o arquivo com notas zeradas**. Sinalize: "Não consegui ler as notas do PDF de <nome>; revisar manualmente." Um arquivo `0/0/0/0/0` polui a base de referência.

### Passo 3 — Extrair as justificativas por competência

Para cada competência (1 a 5), capture o **texto da análise do corretor** sob a seção `COMPETÊNCIA N:` (a parte que vem _depois_ de "Agora vamos a análise…"). Cada justificativa é o conteúdo até a próxima seção `COMPETÊNCIA`/`COMENTÁRIO GERAL`.

- Preserve o conteúdo substantivo (diagnóstico + exemplos de erro/correção que o corretor citou).
- Pode condensar listas de coaching genérico, mas mantenha o que explica **por que** a nota foi aquela.
- Não invente: se uma competência não tiver análise no PDF, deixe a justificativa vazia (e registre que ficou vazia).

### Passo 4 — Transcrever a redação LITERALMENTE

**Etapa mais crítica. Não corrija nada.** O arquivo será usado para calibrar avaliações — se você "limpar" os erros, a calibragem fica falseada.

Transcreva a foto da última página exatamente como está no papel. **Preserve todos os erros**: acentuação, conjugação, concordância, ortografia, pontuação, palavras trocadas/inventadas, repetições, crase. Preserve a divisão em parágrafos. Marque trechos ilegíveis como `[ilegível]`; não preencha com invenção. Se houver rasura substituída, transcreva só a versão final.

### Passo 5 — Gerar um arquivo .txt por aluno

Salve em `scripts/input_referencias/[Nome_Do_Aluno].txt` (crie a pasta se não existir). Use o nome do aluno com espaços trocados por `_` (ex.: `Amanda Rodrigues da Silva` → `Amanda_Rodrigues_da_Silva.txt`), ou o nome-base do PDF.

**Use EXATAMENTE este formato** (as chaves são lidas por `scripts/ingest_rag.py`):

```
TEMA: [tema completo, como no PDF]

NOTA_ESPERADA_TOTAL: [soma C1+C2+C3+C4+C5]
NOTA_ESPERADA_C1: [nota humana]
NOTA_ESPERADA_C2: [nota humana]
NOTA_ESPERADA_C3: [nota humana]
NOTA_ESPERADA_C4: [nota humana]
NOTA_ESPERADA_C5: [nota humana]

JUSTIFICATIVA_C1:
[texto da análise da competência 1]

JUSTIFICATIVA_C2:
[texto da análise da competência 2]

JUSTIFICATIVA_C3:
[texto da análise da competência 3]

JUSTIFICATIVA_C4:
[texto da análise da competência 4]

JUSTIFICATIVA_C5:
[texto da análise da competência 5]

REDACAO:
[transcrição literal da redação manuscrita]
```

Detalhes que precisam ficar exatos:

- As chaves `TEMA:`, `NOTA_ESPERADA_TOTAL:`, `NOTA_ESPERADA_C1:`..`C5:`, `JUSTIFICATIVA_C1:`..`C5:`, `REDACAO:` — maiúsculas, sem cedilha em `REDACAO`, dois-pontos logo após.
- Cada `JUSTIFICATIVA_Cn:` pode ter várias linhas; o parser captura até a próxima chave.
- `REDACAO:` é a última seção e vai até o fim do arquivo.
- **Não** inclua `TEXTOS_MOTIVADORES` (a RAG não usa).

### Passo 6 — Apresentar os arquivos

Liste os `.txt` gerados e diga em uma/duas linhas:

> Preparei N arquivos de referência (tema "[tema]") em `scripts/input_referencias/`. Cada um tem as notas humanas, as justificativas por competência e a transcrição literal. Rode `python scripts/ingest_rag.py` para popular a base vetorial.

## Armadilhas comuns

1. **Confundir o boilerplate de critérios com a justificativa.** A justificativa é a análise _depois_ de "Agora vamos a análise…", não a descrição genérica do topo.
2. **Reflexo de corrigir erros ao transcrever.** Releia a transcrição e confira se os erros do papel foram preservados.
3. **Arredondar notas para múltiplos de 40.** Registre o valor exato da tabela (ex.: 140).
4. **Gerar arquivo com notas 0/0/0/0/0** quando a tabela não foi lida — não faça; sinalize para revisão.
5. **Mudar as chaves do cabeçalho.** Qualquer variação quebra `ingest_rag.py`.
6. **Incluir o COMENTÁRIO GERAL como se fosse de uma competência.** Ele é global; ignore.

## Exemplo (PDF "Abigail Damaris de Oliveira")

- TEMA: `Tema 2 - Impactos ambientais: qual o preço do desenvolvimento?`
- Tabela → C1=120, C2=140, C3=120, C4=120, C5=120, TOTAL=620.
- JUSTIFICATIVA_C1: "O texto apresenta domínio mediano da norma culta, com desvios recorrentes…" (+ os pares "equívoco → correção" citados).
- JUSTIFICATIVA_C2: "A redação aborda o tema … mas tangencia a discussão ao não explorar…".
- … C3, C4, C5 análogos.
- REDACAO: transcrição literal da folha manuscrita (com os erros preservados).
- Arquivo: `scripts/input_referencias/Abigail_Damaris_de_Oliveira.txt`.
