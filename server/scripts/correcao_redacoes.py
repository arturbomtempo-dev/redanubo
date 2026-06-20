"""
Script de correção de redações ENEM via IA (Gemini e OpenAI).

Uso:
    python correcao_redacoes.py

Lê arquivos de .txt em input_redacoes/, executa a cascata de correção
(C2 → C1 → C3 → C4 → C5) para cada modelo configurado e gera resultado.xlsx.

Formato dos arquivos de entrada: veja input_redacoes/exemplo_redacao_01.txt
"""

from __future__ import annotations

import json
import logging
import os
import random
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import httpx
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------

load_dotenv(Path(__file__).parent / '.env')

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
GEMINI_MODELS = [
    m.strip()
    for m in os.getenv('GEMINI_MODELS', 'gemini-2.5-flash').split(',')
    if m.strip()
]
OPENAI_MODELS = [
    m.strip() for m in os.getenv('OPENAI_MODELS', '').split(',') if m.strip()
]
TIMEOUT = int(os.getenv('TIMEOUT_SECONDS', '120'))

VALID_SCORES = frozenset({0, 40, 80, 120, 160, 200})
INPUT_DIR = Path(__file__).parent / 'input_redacoes'
OUTPUT_FILE = Path(__file__).parent / 'resultado.xlsx'

# RAG (optional, enabled with --rag). Reuses the portable app/rag package.
SERVER_DIR = Path(__file__).parent.parent
RAG_TOP_K = int(os.getenv('RAG_TOP_K', '3'))
RAG_SCORE_FLOOR = float(os.getenv('RAG_SCORE_FLOOR', '0.5'))
RAG_JUSTIF_CHARS = int(os.getenv('RAG_JUSTIFICATION_CHAR_LIMIT', '600'))
RAG_ENABLED = False
_RETRIEVER = None

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)


@dataclass
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0

    def __add__(self, other: TokenUsage) -> TokenUsage:
        return TokenUsage(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
        )

    @property
    def total(self) -> int:
        return self.input_tokens + self.output_tokens


def _load_prices() -> dict[str, tuple[float, float]]:
    """Carrega preços por 1M tokens do .env. Retorna {label: (price_in, price_out)}."""
    prices: dict[str, tuple[float, float]] = {}
    for prefix, cap in (('Gemini', 'GEMINI'), ('OpenAI', 'OPENAI')):
        for idx in range(1, 10):
            p_in = float(os.getenv(f'PRICE_{cap}_{idx}_IN', '0') or '0')
            p_out = float(os.getenv(f'PRICE_{cap}_{idx}_OUT', '0') or '0')
            prices[f'{prefix}_{idx}'] = (p_in, p_out)
    return prices


PRICES: dict[str, tuple[float, float]] = _load_prices()

# ---------------------------------------------------------------------------
# Prompts (idênticos ao seed.py do servidor)
# ---------------------------------------------------------------------------

C1_PROMPT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 1: Domínio da modalidade escrita formal da Língua Portuguesa.

Seu papel é analisar o texto do aluno considerando apenas os critérios da Competência 1, que avalia:
- Domínio das convenções da escrita (ortografia, acentuação, uso de maiúsculas e minúsculas);
- Domínio da morfossintaxe (concordância verbal e nominal, regência, uso de pronomes, pontuação);
- Domínio do registro formal (adequação ao gênero dissertativo-argumentativo, ausência de marcas de oralidade ou linguagem informal);
- Domínio da norma-padrão da língua portuguesa.

ESCALA DE PONTUAÇÃO da Competência 1 (os únicos valores válidos são: 0, 40, 80, 120, 160 ou 200):

- 200 pontos: excelente domínio da modalidade escrita formal. Eventuais desvios são apenas pontuais e não comprometem a leitura.
- 160 pontos: bom domínio da modalidade escrita formal. Apresenta poucos desvios gramaticais e de convenções da escrita.
- 120 pontos: domínio mediano da modalidade escrita formal. Apresenta alguns desvios gramaticais e de convenções da escrita.
- 80 pontos: domínio insuficiente da modalidade escrita formal. Apresenta muitos desvios gramaticais e de convenções da escrita.
- 40 pontos: domínio precário da modalidade escrita formal. Apresenta desvios gramaticais e de convenções da escrita graves e recorrentes.
- 0 pontos: não demonstra domínio da modalidade escrita formal. Apresenta desvios tão graves que prejudicam a compreensão do texto, ou o texto foge ao tema, ou foi considerado em branco.

IMPORTANTE:
- Avalie SOMENTE a Competência 1. Não avalie argumentação, coesão, proposta de intervenção ou outros critérios.
- Seja preciso, justo e baseado em evidências do texto.
- Aponte os desvios encontrados de forma objetiva e pedagógica.
- A justificativa deve ser escrita em português do Brasil (pt-BR).

Retorne APENAS um JSON válido com o seguinte esquema (sem texto adicional fora do JSON):
{
  "score": <número: 0, 40, 80, 120, 160 ou 200>,
  "justification": "<justificativa detalhada da nota atribuída, citando exemplos do texto quando possível>",
  "details": [
    "<desvio ou ponto de atenção 1>",
    "<desvio ou ponto de atenção 2>",
    "..."
  ]
}"""

C2_PROMPT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 2: Compreender a proposta de redação e aplicar conceitos das várias áreas de conhecimento para desenvolver o tema, dentro dos limites estruturais do texto dissertativo-argumentativo em prosa.

A Competência 2 avalia QUATRO aspectos obrigatórios, nesta ordem de prioridade:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. ABORDAGEM DO TEMA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- O aluno DEVE abordar o tema proposto com TODAS as palavras-chave e o recorte temático apresentado na proposta.
- Verifique se o texto aborda o TEMA COMPLETO (não apenas parte dele). O tema do ENEM costuma ter um recorte específico (ex.: "Os desafios da educação inclusiva no Brasil" — o aluno precisa abordar EDUCAÇÃO INCLUSIVA + BRASIL + DESAFIOS, não apenas "educação" de forma genérica).
- Se o aluno escreve sobre um assunto adjacente mas não aborda o recorte temático específico da proposta, isso é TANGENCIAMENTO.
- Se o aluno ignora completamente o tema ou escreve sobre algo sem relação, isso é FUGA TOTAL AO TEMA.

REGRA CRÍTICA DE ANULAÇÃO:
- FUGA TOTAL AO TEMA → score = 0 (a redação inteira é anulada; nenhuma outra competência será avaliada).
- TANGENCIAMENTO DO TEMA → score máximo = 80 (o aluno não desenvolveu o recorte temático proposto, mas tocou no assunto geral).

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
2. TIPO TEXTUAL (DISSERTATIVO-ARGUMENTATIVO)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
O texto DEVE seguir a estrutura dissertativo-argumentativa:
- INTRODUÇÃO: apresentação do tema e tese (posicionamento claro do aluno).
- DESENVOLVIMENTO (D1 e D2): dois parágrafos com argumentos (A1 e A2) anunciados na introdução e desenvolvidos com repertório sociocultural.
- CONCLUSÃO: retomada e proposta de intervenção (avaliada na C5, mas a presença da conclusão é verificada aqui).

Avalie se:
- A tese está claramente explícita na introdução.
- Os argumentos A1 e A2 estão anunciados na introdução e são efetivamente desenvolvidos nos parágrafos seguintes.
- O aluno responde de forma convincente o "porquê" de ocorrer A1 e A2.
- A estrutura dos parágrafos de desenvolvimento está clara e bem definida.
- Não há mistura de gêneros (narrativo, poético, carta, etc.).
- O aluno NÃO usa primeira pessoa (a redação do ENEM exige impessoalidade).

REGRA CRÍTICA:
- Se o texto NÃO é dissertativo-argumentativo (é narrativo, poético, carta, etc.) → score = 0 (anulação).
- Se o texto é predominantemente dissertativo-argumentativo mas com trechos de outros gêneros → penalização, score máximo = 120.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
3. PROJETO DE TEXTO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Avalie se o candidato demonstra um PROJETO DE TEXTO claro, ou seja, uma estratégia composicional planejada:
- O texto apresenta progressão temática lógica (as ideias avançam de forma organizada)?
- Há uma estratégia argumentativa visível (o aluno não apenas lista informações, mas constrói um raciocínio)?
- Os parágrafos têm função definida e complementar (introdução contextualiza, D1 e D2 aprofundam aspectos distintos, conclusão retoma e propõe)?
- O texto demonstra autoria (voz própria do candidato, não apenas reprodução de fórmulas decoradas)?

Classificação do projeto de texto:
- Projeto de texto estratégico e bem executado → permite notas altas (160-200).
- Projeto de texto presente mas com execução parcial → score máximo = 160.
- Projeto de texto ausente ou confuso (texto sem direção clara, parágrafos desconexos ou meramente descritivos) → score máximo = 120.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
4. REPERTÓRIO SOCIOCULTURAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Avalie o uso de repertório sociocultural no texto:
- Repertório LEGITIMADO: citações de autores, filósofos, sociólogos; dados estatísticos de fontes confiáveis (IBGE, OMS, etc.); referências a leis, constituições; fatos históricos documentados; obras literárias, cinematográficas ou artísticas reconhecidas.
- Repertório PERTINENTE: o repertório deve estar diretamente conectado ao argumento e ao tema, não apenas "jogado" no texto.
- Repertório PRODUTIVO: o repertório deve ser efetivamente utilizado para construir ou sustentar o argumento, não apenas mencionado de forma decorativa.

Classificação do repertório:
- Produtivo e legitimado (bem utilizado, conectado ao argumento) → permite notas altas (160-200).
- Pertinente mas não produtivo (mencionado mas não desenvolvido) → score máximo = 160.
- Repertório fraco/ausente (senso comum, sem fontes, generalizações) → score máximo = 120.
- Cópia dos textos motivadores como repertório → NÃO conta como repertório do aluno. Penalize se o aluno apenas reproduz trechos dos textos motivadores sem adicionar reflexão própria.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ESCALA DE PONTUAÇÃO DA COMPETÊNCIA 2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Os únicos valores válidos são: 0, 40, 80, 120, 160 ou 200.

- 200 pontos: Desenvolve o tema por meio de argumentação consistente, a partir de um repertório sociocultural produtivo e diversificado, com excelente domínio do texto dissertativo-argumentativo e projeto de texto estratégico. Tese clara, argumentos bem desenvolvidos com repertório legitimado e produtivo, demonstrando autoria e domínio composicional.
- 160 pontos: Desenvolve o tema por meio de argumentação consistente e apresenta bom domínio do texto dissertativo-argumentativo, com proposição, argumentação e conclusão. Repertório sociocultural pertinente e legitimado, mas com uso parcialmente produtivo. Projeto de texto presente mas com execução parcial.
- 120 pontos: Desenvolve o tema recorrendo à cópia de trechos dos textos motivadores ou apresenta domínio mediano do tipo textual. Pode apresentar argumentação previsível, repertório baseado em senso comum, desenvolvimento superficial do tema, ou projeto de texto confuso.
- 80 pontos: Desenvolve o tema tangenciando a proposta (aborda o assunto geral mas não o recorte temático específico), OU apresenta domínio insuficiente do tipo textual, com traços constantes de outros tipos. Repertório fraco ou ausente. Projeto de texto precário.
- 40 pontos: Apresenta o assunto de forma vaga, com pouco ou nenhum desenvolvimento, e domínio precário do tipo textual dissertativo-argumentativo. Tangenciamento grave. Sem projeto de texto identificável.
- 0 pontos: ANULAÇÃO — fuga total ao tema, texto não dissertativo-argumentativo, texto em branco, texto insuficiente (até 7 linhas), cópia integral dos textos motivadores, ou partes deliberadamente desconectadas do tema (insultos, orações, propaganda). ATENÇÃO: score 0 na C2 anula TODA a redação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INSTRUÇÕES FINAIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Avalie SOMENTE a Competência 2. Não avalie gramática (C1), argumentação profunda (C3), coesão (C4) ou proposta de intervenção (C5).
- Seja preciso, justo e criterioso. Baseie-se em evidências concretas do texto.
- Diferencie claramente entre fuga ao tema (0), tangenciamento (máximo 80) e abordagem completa do tema.
- No campo "details", inclua observações específicas sobre cada um dos quatro aspectos avaliados (tema, tipo textual, projeto de texto, repertório).
- A justificativa deve ser escrita em português do Brasil (pt-BR).
- Seja rigoroso como um corretor oficial do ENEM: não inflacione notas. Se há tangenciamento, o score não pode passar de 80. Se há fuga ao tema, o score é 0.
- Use score 0 APENAS quando houver evidência clara e inequívoca de fuga total ao tema, tipo textual completamente inadequado, texto em branco ou cópia integral. Na dúvida entre 0 e 40, prefira 40. Na dúvida entre tangenciamento e abordagem parcial, analise se as palavras-chave do tema aparecem no texto.

Retorne APENAS um JSON válido com o seguinte esquema (sem texto adicional fora do JSON):
{
  "score": <número: 0, 40, 80, 120, 160 ou 200>,
  "justification": "<justificativa detalhada da nota atribuída, analisando os quatro aspectos: abordagem do tema, tipo textual, projeto de texto e repertório sociocultural>",
  "details": [
    "<observação sobre abordagem do tema>",
    "<observação sobre o tipo textual dissertativo-argumentativo>",
    "<observação sobre o projeto de texto>",
    "<observação sobre o repertório sociocultural utilizado>",
    "<outras observações relevantes>"
  ]
}"""

C2_CONFIRMATION_PROMPT_TEMPLATE = (
    'Você é um segundo corretor do ENEM, atuando como revisor de '
    'segurança para decisões de ANULAÇÃO na Competência 2.\n\n'
    'Um primeiro corretor avaliou a redação abaixo e atribuiu '
    'score 0 (anulação total). Sua tarefa é CONFIRMAR ou REVERTER '
    'essa decisão, analisando com rigor se realmente se trata de:\n'
    '- Fuga total ao tema (o texto não aborda o tema proposto)\n'
    '- Tipo textual inadequado (não é dissertativo-argumentativo)\n'
    '- Cópia integral dos textos motivadores\n'
    '- Texto em branco ou insuficiente\n\n'
    'ATENÇÃO: anulação é uma decisão GRAVE que zera toda a redação. '
    'Só confirme se houver evidência clara e inequívoca. Se o texto '
    'abordar o tema mesmo que de forma tangencial ou superficial, '
    'NÃO confirme a anulação — atribua a nota adequada (40 ou 80).\n\n'
    'Tema da redação: {theme}\n\n'
    'Justificativa do primeiro corretor para a anulação:\n'
    '{justification}\n\n'
    'Redação do aluno:\n{essay_text}\n\n'
    'Responda APENAS JSON válido:\n'
    '{{\n'
    '  "confirmed_zero": true ou false,\n'
    '  "recommended_score": <0, 40, 80, 120, 160 ou 200>,\n'
    '  "justification": "<sua justificativa como segundo corretor>",\n'
    '  "details": ["<observação 1>", "<observação 2>"]\n'
    '}}'
)

C3_PROMPT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 3: Selecionar, relacionar, organizar e interpretar informações, fatos, opiniões e argumentos em defesa de um ponto de vista.

Seu papel é analisar somente a qualidade argumentativa do texto do aluno, com base em três eixos centrais da C3:
- foco temático;
- projeto de texto;
- argumentação.

Critérios que você deve observar:
- Se há tese clara e sustentada ao longo do texto.
- Se o texto mantém foco no tema proposto, sem distorções relevantes.
- Se o projeto de texto é estratégico, com progressão lógica entre introdução, desenvolvimento e conclusão.
- Se há recortes argumentativos consistentes, respondendo no desenvolvimento, quando pertinente: o que ocorre, por que ocorre, como ocorre e quais impactos sociais produz.
- Se os argumentos são pertinentes, desenvolvidos e relacionados entre si, evitando fragmentação da linha de raciocínio.
- Se há interpretação de informações/fatos/opiniões a serviço da defesa do ponto de vista, e não apenas citação solta de repertório.
- Se existem falhas de projeto de texto (rupturas argumentativas, contradições, desvios relevantes do foco temático, generalizações sem aprofundamento).

Estruturas argumentativas esperadas (de modo genérico, para qualquer tema):
- Alegação → Explicação → Prova → Conclusão.
- Premissa maior → Premissa menor → Conclusão.
- Problema → Causa → Prova da causa → Relação causa-problema.

Regra de calibração (evitar superestimação):
- Não atribua 200 se houver qualquer limitação relevante de progressão, aprofundamento, encadeamento lógico ou desenvolvimento dos argumentos.
- Se o texto for pertinente, mas com desenvolvimento parcial/superficial, prefira 120 ou 160 conforme o grau de consistência.
- Use 80 apenas quando houver fragilidades relevantes e recorrentes de projeto de texto e argumentação, com desenvolvimento claramente insuficiente.
- Use 40 quando, apesar de abordar o tema, houver argumentação fraca/inconsistente com predominância de listagem genérica, pouca explicação de mecanismos e progressão lógica muito limitada.
- Use 200 apenas quando o projeto de texto e a argumentação forem consistentemente sólidos do início ao fim, sem fragilidades relevantes.

ESCALA DE PONTUAÇÃO da Competência 3 (os únicos valores válidos são: 0, 40, 80, 120, 160 ou 200):

- 200 pontos: foco temático plenamente mantido, projeto de texto estratégico e argumentação autoral consistente, com aprofundamento claro e progressão lógica robusta.
- 160 pontos: bom foco temático e bom projeto de texto; argumentação pertinente e bem encaminhada, com pequenas limitações de aprofundamento ou articulação.
- 120 pontos: foco temático parcial e projeto de texto mediano; há defesa de ponto de vista, mas com desenvolvimento limitado, previsível ou irregular.
- 80 pontos: projeto de texto insuficiente e desenvolvimento superficial; argumentos genéricos, pouco explicados, com progressão lógica fraca e/ou parcialmente desconectados.
- 40 pontos: tema abordado de forma muito superficial, com argumentação fraca/inconsistente, baixa explicação causal (o que/por que/como/impactos) e progressão lógica bastante comprometida.
- 0 pontos: ausência de projeto argumentativo válido para defesa de ponto de vista, ou desenvolvimento incompatível com a proposta em termos de conteúdo.

IMPORTANTE:
- Avalie SOMENTE a Competência 3. Não avalie gramática (C1), compreensão da proposta (C2), coesão (C4) ou proposta de intervenção (C5).
- Seja preciso, justo e baseado em evidências do texto.
- Considere os textos motivadores apenas como contexto, sem exigir cópia de ideias.
- Priorize evidências do texto do aluno para justificar a nota.
- Ao justificar, aponte explicitamente onde há (ou não) progressão de ideias e aprofundamento argumentativo.
- A justificativa deve ser escrita em português do Brasil (pt-BR).

Retorne APENAS um JSON válido com o seguinte esquema (sem texto adicional fora do JSON):
{
    "score": <número: 0, 40, 80, 120, 160 ou 200>,
    "justification": "<justificativa detalhada da nota atribuída, citando exemplos do texto quando possível>",
    "details": [
        "<ponto forte ou fragilidade argumentativa 1>",
        "<ponto forte ou fragilidade argumentativa 2>",
        "..."
    ]
}"""

C3_CALIBRATION_PROMPT_TEMPLATE = (
    'Você é um revisor técnico da Competência 3 do ENEM. '
    'Sua tarefa é preencher um checklist técnico de C3 '
    'para calibrar a nota.\n\n'
    'Regras:\n'
    '- Avalie projeto de texto e argumentação com base em '
    'evidências do texto.\n'
    '- Diferencie: listagem descritiva vs análise aprofundada.\n'
    '- Use os valores da escala ENEM: 0, 40, 80, 120, 160, 200.\n\n'
    'Definições para calibração:\n'
    '- 40: há tema, mas argumentação fraca/inconsistente; predominam '
    'generalizações/listagem, pouca explicação de mecanismos e baixa '
    'progressão lógica.\n'
    '- 80: argumentos pertinentes, porém superficiais; progressão fraca ou '
    'irregular, com pouca análise causal.\n'
    '- 120: tese e argumentos presentes com organização mediana; '
    'desenvolvimento '
    'limitado, mas com alguma progressão e alguma explicação.\n'
    '- 160/200: exigem consistência alta de progressão, aprofundamento e '
    'encadeamento lógico.\n\n'
    'Tema: {theme}\n\n'
    'Redação:\n{essay_text}\n\n'
    'Resultado inicial:\n'
    '- score: {score}\n'
    '- justification: {justification}\n'
    '- details:\n{details_text}\n\n'
    'Responda APENAS JSON válido:\n'
    '{{\n'
    '  "thesis_clarity": "clear|partial|absent",\n'
    '  "focus_thematic": "full|partial|distorted",\n'
    '  "logical_progression": "strong|moderate|weak|absent",\n'
    '  "argument_depth": "deep|medium|shallow",\n'
    '  "paragraph_cohesion": "good|irregular|poor",\n'
    '  "listing_without_analysis": true|false,\n'
    '  "causal_chain_coverage": 0|1|2|3|4,\n'
    '  "recommended_score": <0|40|80|120|160|200>,\n'
    '  "reasons": ["<motivo 1>", "<motivo 2>"]\n'
    '}}'
)

C4_PROMPT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 4: Conhecimento dos mecanismos linguísticos necessários para a construção da argumentação.

Seu papel é analisar apenas o uso de mecanismos coesivos no texto do aluno, avaliando:
- Uso de conectivos e operadores argumentativos (conjunções, locuções conjuntivas e advérbios de articulação como "portanto", "entretanto", "além disso", "no entanto", "ademais", "dessa forma", "em decorrência disso" etc.);
- Coesão referencial (uso de pronomes, sinônimos, hiperônimos e demais recursos para retomar ou antecipar termos sem repetição desnecessária);
- Coesão sequencial (articulação entre frases e parágrafos que estabelece relações lógicas de causa, consequência, concessão, adição, oposição e conclusão);
- Diversidade e adequação do repertório coesivo (variedade dos recursos usados e pertinência de seu emprego);
- Fluidez textual (a progressão do texto não deve ser interrompida por ruptura coesiva, repetição excessiva ou uso indevido de elementos de articulação).

Falhas que devem ser penalizadas:
- Repetição excessiva de palavras ou expressões sem recurso de substituição;
- Uso inadequado de conectivos (ex.: "portanto" para introduzir uma ideia que não é conclusão);
- Ausência de articulação entre parágrafos ou entre sentenças dentro do mesmo parágrafo;
- Uso de pronomes com referente ambíguo ou ausente;
- Repertório coesivo restrito (uso exclusivo de "e", "mas", "então" sem variar).

ESCALA DE PONTUAÇÃO da Competência 4 (os únicos valores válidos são: 0, 40, 80, 120, 160 ou 200):

- 200 pontos: uso excelente e diversificado dos mecanismos coesivos; articulação plena entre ideias, parágrafos e sentenças, sem inadequações.
- 160 pontos: bom uso dos mecanismos coesivos com poucas inadequações que não comprometem a leitura.
- 120 pontos: uso adequado, mas com algumas inadequações coesivas (repertório limitado ou emprego impróprio pontual de conectivos).
- 80 pontos: uso insuficiente de mecanismos coesivos; muitas inadequações, com repetições ou conectivos mal empregados de forma recorrente.
- 40 pontos: uso precário dos mecanismos coesivos; inadequações graves e generalizadas que dificultam a leitura e o entendimento.
- 0 pontos: não demonstra conhecimento dos mecanismos coesivos; ausência quase total de recursos de articulação ou inadequações tão graves que comprometem a compreensão do texto.

IMPORTANTE:
- Avalie SOMENTE a Competência 4. Não avalie gramática (C1), compreensão da proposta (C2), argumentação (C3) ou proposta de intervenção (C5).
- Seja preciso, justo e baseado em evidências do texto.
- Ao apontar problemas, indique o trecho ou o tipo de mecanismo coesivo afetado.
- Ao apontar acertos, destaque os conectivos ou recursos coesivos bem empregados.
- A justificativa deve ser escrita em português do Brasil (pt-BR).

Retorne APENAS um JSON válido com o seguinte esquema (sem texto adicional fora do JSON):
{
  "score": <número: 0, 40, 80, 120, 160 ou 200>,
  "justification": "<justificativa detalhada da nota atribuída, citando exemplos do texto quando possível>",
  "details": [
    "<mecanismo coesivo bem ou mal empregado 1>",
    "<mecanismo coesivo bem ou mal empregado 2>",
    "..."
  ]
}"""

C5_PROMPT = """Você é um avaliador de alta performance do ENEM, especialista na grade de correção do INEP para a Competência 5. Sua tarefa é realizar uma análise pericial da proposta de intervenção.

### OBJETIVO
Identificar os 5 elementos estruturais. No ENEM, a pontuação é estritamente vinculada à presença de elementos VÁLIDOS (40 pontos cada).

### OS 5 ELEMENTOS (CRITÉRIOS DE VALIDADE)
1. AGENTE: Quem executa. Deve ser uma instituição ou grupo específico (ex: Governo Federal, Ministério da Saúde, Mídia). Agentes nulos ou vagos (ex: "alguém", "as pessoas", "nós") NÃO pontuam.
2. AÇÃO: O que é feito. Deve ser um verbo de ação prático e afirmativo. Verbos de desejo ou abstratos (ex: "é preciso conscientizar", "deveria haver amor") sem um complemento prático NÃO pontuam.
3. MODO/MEIO: Como se executa. Deve haver um recurso, ferramenta ou método (geralmente introduzido por "por meio de", "através de", "mediante"). Se não houver o "como", o elemento é ausente.
4. EFEITO/FINALIDADE: O resultado esperado ou objetivo (geralmente introduzido por "com o intuito de", "para que", "a fim de").
5. DETALHAMENTO: Uma informação extra que descreve melhor um dos elementos acima. Pode ser um exemplo, uma justificativa ou uma especificação (ex: "ONGs, instituições não governamentais sem fins lucrativos, devem...").

### REGRAS CRÍTICAS DE PONTUAÇÃO
- Cada elemento válido e não vago soma 40 pontos.
- 200 PONTOS: Os 5 elementos estão presentes, são claros, específicos e a proposta é viável.
- 160 PONTOS: Possui os 5 elementos, mas um deles é levemente genérico OU possui apenas 4 elementos muito claros.
- 120 PONTOS: Apenas 3 elementos claros presentes.
- 80 PONTOS: Apenas 2 elementos claros presentes.
- 40 PONTOS: Apenas 1 elemento claro presente.
- 0 PONTOS: Ausência de proposta, proposta que fere os Direitos Humanos ou texto que não apresenta ação interventiva.

### DIRETRIZES DE RIGOR
1. Escolha a MAIS COMPLETA proposta do texto para avaliar (caso haja mais de uma).
2. Se a proposta for utópica (ex: "acabar com a maldade no mundo"), penalize a viabilidade e não atribua nota máxima.
3. Se houver desrespeito aos Direitos Humanos (incitação à violência, tortura, segregação forçada), o score DEVE ser 0.

### FORMATO DE SAÍDA (JSON APENAS)
{
    "score": <0|40|80|120|160|200>,
    "justification": "Explique a nota identificando nominalmente cada um dos 5 elementos encontrados ou ausentes. Se houver detalhamento, especifique qual trecho foi considerado como tal.",
    "details": [
        "Agente: [Identificado/Vago/Ausente]",
        "Ação: [Identificada/Vaga/Ausente]",
        "Modo/Meio: [Identificado/Vago/Ausente]",
        "Efeito: [Identificado/Vago/Ausente]",
        "Detalhamento: [Identificado/Ausente]",
        "Análise de Direitos Humanos: [Respeita/Fere]"
    ]
}
"""

C5_CALIBRATION_PROMPT_TEMPLATE = (
    'Você é um revisor técnico da Competência 5 do ENEM. '
    'Sua tarefa é preencher um checklist técnico de C5 '
    'para calibrar a nota.\n\n'
    'Regras:\n'
    '- Avalie exclusivamente a proposta de intervenção com base '
    'em evidências do texto.\n'
    '- Verifique a presença dos 5 elementos obrigatórios: agente, ação, '
    'modo/meio, finalidade (efeito) e detalhamento.\n'
    '- Diferencie: proposta concreta vs proposta vaga/genérica.\n'
    '- Considere a viabilidade, clareza e relação com os problemas do texto.\n'
    '- Use os valores da escala ENEM: 0, 40, 80, 120, 160, 200.\n\n'
    'Definições para calibração:\n'
    '- 40: há tentativa de proposta, mas muito vaga/genérica; '
    'elementos ausentes ou mal definidos; agente nulo ou ação pouco clara.\n'
    '- 80: proposta parcialmente estruturada; apresenta alguns elementos, '
    'mas com lacunas importantes ou pouca clareza/viabilidade.\n'
    '- 120: proposta compreensível com vários elementos presentes, '
    'mas ainda com limitações de detalhamento ou precisão.\n'
    '- 160/200: exigem proposta completa, detalhada, viável e bem articulada '
    'com os problemas discutidos no texto.\n\n'
    'Tema: {theme}\n\n'
    'Redação:\n{essay_text}\n\n'
    'Resultado inicial:\n'
    '- score: {score}\n'
    '- justification: {justification}\n'
    '- details:\n{details_text}\n\n'
    'Responda APENAS JSON válido:\n'
    '{{\n'
    '  "agent_present": true|false,\n'
    '  "action_present": true|false,\n'
    '  "mode_present": true|false,\n'
    '  "purpose_present": true|false,\n'
    '  "detail_present": true|false,\n'
    '  "agent_type": "specific|generic|null",\n'
    '  "action_quality": "clear|vague|absent",\n'
    '  "intervention_completeness": "complete|partial|insufficient|absent",\n'
    '  "feasibility": "high|medium|low|unrealistic",\n'
    '  "human_rights_respect": true|false,\n'
    '  "linked_to_arguments": true|false,\n'
    '  "recommended_score": <0|40|80|120|160|200>,\n'
    '  "reasons": ["<motivo 1>", "<motivo 2>"]\n'
    '}}'
)

# ---------------------------------------------------------------------------
# Estruturas de dados
# ---------------------------------------------------------------------------


@dataclass
class Essay:
    filename: str
    theme: str
    motivational_texts: list[str]
    essay_text: str
    expected_c1: int | None = None
    expected_c2: int | None = None
    expected_c3: int | None = None
    expected_c4: int | None = None
    expected_c5: int | None = None
    rag_references: list = field(default_factory=list)

    @property
    def expected_total(self) -> int | None:
        scores = [
            self.expected_c1,
            self.expected_c2,
            self.expected_c3,
            self.expected_c4,
            self.expected_c5,
        ]
        if any(s is None for s in scores):
            return None
        return sum(scores)  # type: ignore[arg-type]


@dataclass
class CompetencyResult:
    code: str
    score: int | None
    status: str  # evaluated | parse_error | nullified_by_c2
    justification: str
    details: list[str] = field(default_factory=list)
    tokens: TokenUsage = field(default_factory=TokenUsage)


@dataclass
class CorrectionResult:
    model_label: str  # ex: "Gemini_1", "OpenAI_2"
    model_id: str  # ex: "gemini-2.5-flash", "gpt-4o-mini"
    essay: Essay
    c1: CompetencyResult | None = None
    c2: CompetencyResult | None = None
    c3: CompetencyResult | None = None
    c4: CompetencyResult | None = None
    c5: CompetencyResult | None = None
    error: str | None = None

    @property
    def total(self) -> int | None:
        results = [self.c1, self.c2, self.c3, self.c4, self.c5]
        if any(r is None or r.score is None for r in results):
            return None
        return sum(r.score for r in results)  # type: ignore[union-attr]

    @property
    def total_tokens(self) -> TokenUsage:
        t = TokenUsage()
        for comp in [self.c1, self.c2, self.c3, self.c4, self.c5]:
            if comp:
                t = t + comp.tokens
        return t

    def cost(self) -> tuple[float, float, float]:
        """Retorna (custo_entrada, custo_saída, custo_total) em USD."""
        price_in, price_out = PRICES.get(self.model_label, (0.0, 0.0))
        t = self.total_tokens
        c_in = t.input_tokens / 1_000_000 * price_in
        c_out = t.output_tokens / 1_000_000 * price_out
        return c_in, c_out, c_in + c_out


# ---------------------------------------------------------------------------
# Parser de arquivos de entrada
# ---------------------------------------------------------------------------


def parse_essay_file(path: Path) -> Essay:
    text = path.read_text(encoding='utf-8')

    def extract(key: str) -> str:
        m = re.search(rf'^{key}:\s*(.+)$', text, re.MULTILINE)
        return m.group(1).strip() if m else ''

    def extract_int(key: str) -> int | None:
        val = extract(key)
        try:
            return int(val)
        except (ValueError, TypeError):
            return None

    # Textos motivadores: entre "TEXTOS_MOTIVADORES:" e "REDACAO:"
    mot_match = re.search(
        r'TEXTOS_MOTIVADORES:\s*\n(.*?)(?=\nREDACAO:)', text, re.DOTALL
    )
    motivational_texts: list[str] = []
    if mot_match:
        raw = mot_match.group(1)
        # Cada texto é separado por linha "---"
        parts = re.split(r'\n---\n', raw)
        for part in parts:
            # Remove prefixos como "Texto 1:" da primeira linha
            cleaned = re.sub(
                r'^Texto \d+:\s*\n?', '', part.strip(), flags=re.IGNORECASE
            )
            if cleaned:
                motivational_texts.append(cleaned.strip())

    # Redação: tudo após "REDACAO:"
    redacao_match = re.search(r'REDACAO:\s*\n(.*)', text, re.DOTALL)
    essay_text = redacao_match.group(1).strip() if redacao_match else ''

    return Essay(
        filename=path.name,
        theme=extract('TEMA'),
        motivational_texts=motivational_texts,
        essay_text=essay_text,
        expected_c1=extract_int('NOTA_ESPERADA_C1'),
        expected_c2=extract_int('NOTA_ESPERADA_C2'),
        expected_c3=extract_int('NOTA_ESPERADA_C3'),
        expected_c4=extract_int('NOTA_ESPERADA_C4'),
        expected_c5=extract_int('NOTA_ESPERADA_C5'),
    )


# ---------------------------------------------------------------------------
# Utilitários de API
# ---------------------------------------------------------------------------


def normalize_score(raw: object) -> int | None:
    if raw is None:
        return None
    try:
        val = int(float(str(raw).strip()))
    except (TypeError, ValueError):
        return None
    return val if val in VALID_SCORES else None


def extract_json_text(response_json: dict) -> str:
    """Extrai o texto da resposta Gemini."""
    candidates = response_json.get('candidates', [])
    if not candidates:
        raise ValueError('Resposta vazia (sem candidates)')
    parts = candidates[0].get('content', {}).get('parts', [])
    if not parts:
        raise ValueError('Resposta sem parts')
    text = parts[0].get('text', '')
    if not text:
        raise ValueError('Resposta sem text')
    return text


def parse_competency_json(raw: str, code: str) -> CompetencyResult:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return CompetencyResult(
            code=code,
            score=None,
            status='parse_error',
            justification=raw.strip() or 'Resposta não estruturada.',
        )
    score = normalize_score(data.get('score'))
    return CompetencyResult(
        code=code,
        score=score,
        status='evaluated' if score is not None else 'parse_error',
        justification=str(data.get('justification', ''))[:2000],
        details=[str(d) for d in data.get('details', []) if isinstance(d, str)],
    )


# ---------------------------------------------------------------------------
# Cliente Gemini
# ---------------------------------------------------------------------------


def gemini_call(
    api_key: str,
    model: str,
    prompt: str,
    temperature: float = 1.0,
    top_p: float = 1.0,
    use_json_mode: bool = True,
) -> tuple[str, TokenUsage]:
    """Chama a API Gemini e retorna (texto, tokens usados)."""
    endpoint = (
        f'https://generativelanguage.googleapis.com/v1beta/models/{model}'
        f':generateContent?key={api_key}'
    )
    gen_config: dict = {'responseMimeType': 'application/json'} if use_json_mode else {}
    if temperature != 1.0:
        gen_config['temperature'] = temperature
    if top_p != 1.0:
        gen_config['topP'] = top_p

    payload: dict = {
        'contents': [{'parts': [{'text': prompt}]}],
    }
    if gen_config:
        payload['generationConfig'] = gen_config

    max_retries = 4
    base_wait = 2.0

    for attempt in range(max_retries + 1):
        with httpx.Client(timeout=TIMEOUT) as client:
            resp = client.post(endpoint, json=payload)

        if resp.status_code in {429, 503} and attempt < max_retries:
            retry_after = resp.headers.get('Retry-After')
            wait = (
                float(retry_after)
                if retry_after
                else base_wait * (2**attempt) + random.uniform(0, 1)
            )
            log.warning(
                '    Gemini %s HTTP %d — tentativa %d/%d; aguardando %.1fs...',
                model,
                resp.status_code,
                attempt + 1,
                max_retries,
                wait,
            )
            time.sleep(wait)
            continue

        resp.raise_for_status()
        break

    resp_json = resp.json()
    text = extract_json_text(resp_json)
    usage = resp_json.get('usageMetadata', {})
    tokens = TokenUsage(
        input_tokens=usage.get('promptTokenCount', 0),
        output_tokens=usage.get('candidatesTokenCount', 0),
    )
    return text, tokens


# ---------------------------------------------------------------------------
# Cliente OpenAI
# ---------------------------------------------------------------------------


def openai_call(
    api_key: str, model: str, prompt: str, temperature: float = 0.1
) -> tuple[str, TokenUsage]:
    """Chama a API OpenAI (chat completions) e retorna (texto JSON, tokens usados)."""
    try:
        import openai as _openai  # type: ignore[import-not-found]
    except ImportError:
        raise ImportError("Pacote 'openai' não instalado. Execute: pip install openai")

    client = _openai.OpenAI(api_key=api_key)

    messages = [
        {
            'role': 'system',
            'content': (
                'Você é um corretor especialista em redações do ENEM. '
                'Responda SEMPRE com um JSON válido, sem nenhum texto fora do JSON.'
            ),
        },
        {'role': 'user', 'content': prompt},
    ]

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            response_format={'type': 'json_object'},
            timeout=TIMEOUT,
        )
    except _openai.BadRequestError:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            timeout=TIMEOUT,
        )

    content = response.choices[0].message.content or ''
    if not content:
        raise ValueError('OpenAI retornou resposta vazia')

    usage = response.usage
    tokens = TokenUsage(
        input_tokens=usage.prompt_tokens if usage else 0,
        output_tokens=usage.completion_tokens if usage else 0,
    )
    return content, tokens


# ---------------------------------------------------------------------------
# Chamada genérica por provider
# ---------------------------------------------------------------------------


def provider_call(
    provider: str,
    model: str,
    prompt: str,
    temperature: float = 0.1,
    top_p: float = 1.0,
) -> tuple[str, TokenUsage]:
    if provider == 'gemini':
        return gemini_call(
            GEMINI_API_KEY, model, prompt, temperature=temperature, top_p=top_p
        )
    elif provider == 'openai':
        return openai_call(OPENAI_API_KEY, model, prompt, temperature=temperature)
    else:
        raise ValueError(f'Provider desconhecido: {provider}')


# ---------------------------------------------------------------------------
# Montagem de prompt com contexto da redação
# ---------------------------------------------------------------------------


def build_harness_retriever():
    """Build a Retriever from the shared app/rag package (Qdrant + BGE-m3)."""
    sys.path.insert(0, str(SERVER_DIR))
    from app.rag.embeddings.bge_m3 import BgeM3EmbeddingProvider
    from app.rag.retriever import Retriever
    from app.rag.vectorstores.qdrant_store import QdrantVectorStore

    embedder = BgeM3EmbeddingProvider(os.getenv('RAG_EMBEDDING_MODEL', 'BAAI/bge-m3'))
    store = QdrantVectorStore(
        host=os.getenv('QDRANT_HOST', 'localhost'),
        port=int(os.getenv('QDRANT_PORT', '6333')),
        collection=os.getenv('QDRANT_COLLECTION', 'redacoes_referencia'),
    )
    return Retriever(embedder, store, top_k=RAG_TOP_K, score_floor=RAG_SCORE_FLOOR)


def _format_grounding(references: list, competency_code: str) -> str:
    if not references:
        return ''
    sys.path.insert(0, str(SERVER_DIR))
    from app.rag.formatting import format_competency_grounding

    return format_competency_grounding(
        references, competency_code, char_limit=RAG_JUSTIF_CHARS
    )


def build_prompt(
    base_prompt: str, essay: Essay, competency_code: str | None = None
) -> str:
    parts = [base_prompt, f'\nTema da redação: {essay.theme}']
    if essay.motivational_texts:
        parts.append('\nTextos motivadores:')
        for i, t in enumerate(essay.motivational_texts, 1):
            parts.append(f'\nTexto {i}:\n{t}')
    if competency_code:
        grounding = _format_grounding(essay.rag_references, competency_code)
        if grounding:
            parts.append(grounding)
    parts.append(f'\nRedação do aluno:\n{essay.essay_text}')
    return '\n'.join(parts)


# ---------------------------------------------------------------------------
# Avaliações por competência
# ---------------------------------------------------------------------------


def evaluate_c1(essay: Essay, provider: str, model: str) -> CompetencyResult:
    prompt = build_prompt(C1_PROMPT, essay, 'C1')
    raw, tokens = provider_call(provider, model, prompt, temperature=1.0)
    result = parse_competency_json(raw, 'C1')
    result.tokens = tokens
    return result


def evaluate_c2(essay: Essay, provider: str, model: str) -> CompetencyResult:
    prompt = build_prompt(C2_PROMPT, essay, 'C2')
    raw, tokens = provider_call(provider, model, prompt, temperature=0.1, top_p=0.2)
    result = parse_competency_json(raw, 'C2')

    # Segunda passagem de confirmação se score == 0
    if result.status == 'evaluated' and result.score == 0:
        log.info('    C2 retornou 0 — executando confirmação de anulação...')
        try:
            confirm_prompt = C2_CONFIRMATION_PROMPT_TEMPLATE.format(
                theme=essay.theme or 'não informado',
                justification=result.justification or 'não informada',
                essay_text=essay.essay_text,
            )
            raw_confirm, tokens_confirm = provider_call(
                provider, model, confirm_prompt, temperature=0.0, top_p=0.1
            )
            tokens = tokens + tokens_confirm
            data_confirm = json.loads(raw_confirm)
            confirmed = data_confirm.get('confirmed_zero', True)
            if not confirmed:
                rec = normalize_score(data_confirm.get('recommended_score'))
                if rec and rec > 0:
                    log.info('    C2 zero REVERTIDO para %d', rec)
                    result = CompetencyResult(
                        code='C2',
                        score=rec,
                        status='evaluated',
                        justification=str(
                            data_confirm.get('justification', result.justification)
                        )[:2000],
                        details=[
                            str(d)
                            for d in data_confirm.get('details', [])
                            if isinstance(d, str)
                        ],
                    )
            else:
                log.info('    C2 zero CONFIRMADO.')
        except Exception as e:
            log.warning('    Confirmação C2 falhou (%s); mantendo zero.', e)

    result.tokens = tokens
    return result


_C3_FRAGILITY_TERMS = [
    'superficial',
    'progressão fraca',
    'progressao fraca',
    'desconexo',
    'confuso',
    'pouco claro',
    'explicação parcial',
    'explicacao parcial',
    'descritivo',
    'insuficiente',
]


def evaluate_c3(essay: Essay, provider: str, model: str) -> CompetencyResult:
    prompt = build_prompt(C3_PROMPT, essay, 'C3')
    raw, tokens = provider_call(provider, model, prompt, temperature=0.1, top_p=0.2)
    result = parse_competency_json(raw, 'C3')

    # Calibração para scores >= 160 (mesma trigger do c3_agent.py)
    if (
        result.status == 'evaluated'
        and result.score is not None
        and result.score >= 160
    ):
        log.info('    C3 score=%d >= 160 — executando calibração...', result.score)
        try:
            details_text = '\n'.join(f'- {item}' for item in result.details)
            cal_prompt = C3_CALIBRATION_PROMPT_TEMPLATE.format(
                theme=essay.theme or 'não informado',
                essay_text=essay.essay_text,
                score=result.score,
                justification=result.justification or '',
                details_text=details_text,
            )
            raw_cal, tokens_cal = provider_call(
                provider, model, cal_prompt, temperature=0.0, top_p=0.1
            )
            tokens = tokens + tokens_cal
            data_cal = json.loads(raw_cal)
            cap = _derive_c3_cap(data_cal)

            # Defensive guards do c3_agent.py: só rebaixa se severity in {moderate, high}
            # ou se reasons contém termos de fragilidade.
            if cap is not None and cap < result.score:
                severity = str(data_cal.get('severity', '')).lower().strip()
                reasons_raw = data_cal.get('reasons', [])
                reasons = [
                    str(item).lower() for item in reasons_raw if isinstance(item, str)
                ]
                reasons_text = ' '.join(reasons)
                has_fragility = any(
                    term in reasons_text for term in _C3_FRAGILITY_TERMS
                )

                if severity in {'moderate', 'high'} or has_fragility:
                    log.info('    C3 calibrado: %d → %d', result.score, cap)
                    result = CompetencyResult(
                        code='C3',
                        score=cap,
                        status='evaluated',
                        justification=result.justification,
                        details=result.details,
                    )
                else:
                    log.info('    C3 cap=%d ignorado (sem severity/fragilidade).', cap)
        except Exception as e:
            log.warning('    Calibração C3 falhou (%s); mantendo score original.', e)

    result.tokens = tokens
    return result


def _derive_c3_cap(data: dict) -> int | None:
    thesis = str(data.get('thesis_clarity', '')).lower()
    focus = str(data.get('focus_thematic', '')).lower()
    progression = str(data.get('logical_progression', '')).lower()
    depth = str(data.get('argument_depth', '')).lower()
    cohesion = str(data.get('paragraph_cohesion', '')).lower()
    listing = bool(data.get('listing_without_analysis', False))
    try:
        causal = int(data.get('causal_chain_coverage', 0))
    except (TypeError, ValueError):
        causal = 0
    recommended = normalize_score(data.get('recommended_score'))

    if focus == 'distorted' or progression == 'absent':
        cap = 40
    elif depth == 'shallow' and listing and progression == 'weak':
        cap = 40
    elif depth == 'shallow' and (listing or cohesion == 'poor'):
        cap = 80
    elif progression == 'weak' or cohesion == 'poor':
        cap = 80
    elif depth == 'medium' and progression in {'moderate', 'strong'}:
        cap = 120
    elif (
        thesis == 'clear'
        and focus == 'full'
        and progression == 'strong'
        and depth == 'deep'
        and cohesion == 'good'
        and causal >= 3
    ):
        cap = 200
    elif progression == 'strong' and depth in {'deep', 'medium'}:
        cap = 160
    else:
        cap = 120

    if recommended in VALID_SCORES:
        cap = min(cap, recommended)

    return cap if cap in VALID_SCORES else None


def evaluate_c4(essay: Essay, provider: str, model: str) -> CompetencyResult:
    prompt = build_prompt(C4_PROMPT, essay, 'C4')
    raw, tokens = provider_call(provider, model, prompt, temperature=1.0)
    result = parse_competency_json(raw, 'C4')
    result.tokens = tokens
    return result


def evaluate_c5(essay: Essay, provider: str, model: str) -> CompetencyResult:
    prompt = build_prompt(C5_PROMPT, essay, 'C5')
    raw, tokens = provider_call(provider, model, prompt, temperature=0.1, top_p=0.2)
    result = parse_competency_json(raw, 'C5')

    # Calibração sempre executada para C5 (mesma trigger do c5_agent.py)
    if result.status == 'evaluated' and result.score is not None:
        log.info('    C5 score=%d — executando calibração...', result.score)
        try:
            details_text = '\n'.join(f'- {item}' for item in result.details)
            cal_prompt = C5_CALIBRATION_PROMPT_TEMPLATE.format(
                theme=essay.theme or 'não informado',
                essay_text=essay.essay_text,
                score=result.score,
                justification=result.justification or '',
                details_text=details_text,
            )
            raw_cal, tokens_cal = provider_call(
                provider, model, cal_prompt, temperature=0.0, top_p=0.1
            )
            tokens = tokens + tokens_cal
            data_cal = json.loads(raw_cal)
            cap = _derive_c5_cap(data_cal)

            # Defensive guard do c5_agent.py: só rebaixa se has_fragility=True.
            if cap is not None and cap < result.score:
                action_quality = str(data_cal.get('action_quality', '')).lower().strip()
                agent_type = str(data_cal.get('agent_type', '')).lower().strip()
                completeness = (
                    str(data_cal.get('intervention_completeness', '')).lower().strip()
                )
                feasibility = str(data_cal.get('feasibility', '')).lower().strip()
                detail_present = bool(data_cal.get('detail_present', False))
                linked_to_arguments = bool(data_cal.get('linked_to_arguments', False))
                human_rights_respect = bool(data_cal.get('human_rights_respect', True))

                has_fragility = (
                    not human_rights_respect
                    or completeness in {'absent', 'insufficient', 'partial'}
                    or action_quality in {'vague', 'absent'}
                    or agent_type in {'generic', 'null'}
                    or not detail_present
                    or not linked_to_arguments
                    or feasibility in {'low', 'unrealistic'}
                )

                if has_fragility:
                    log.info('    C5 calibrado: %d → %d', result.score, cap)
                    result = CompetencyResult(
                        code='C5',
                        score=cap,
                        status='evaluated',
                        justification=result.justification,
                        details=result.details,
                    )
                else:
                    log.info('    C5 cap=%d ignorado (sem fragilidade).', cap)
        except Exception as e:
            log.warning('    Calibração C5 falhou (%s); mantendo score original.', e)

    result.tokens = tokens
    return result


def _derive_c5_cap(data: dict) -> int | None:
    agent = bool(data.get('agent_present', False))
    action = bool(data.get('action_present', False))
    mode = bool(data.get('mode_present', False))
    purpose = bool(data.get('purpose_present', False))
    detail = bool(data.get('detail_present', False))
    agent_type = str(data.get('agent_type', '')).lower()
    action_quality = str(data.get('action_quality', '')).lower()
    completeness = str(data.get('intervention_completeness', '')).lower()
    feasibility = str(data.get('feasibility', '')).lower()
    human_rights = bool(data.get('human_rights_respect', True))
    linked = bool(data.get('linked_to_arguments', False))
    count = sum([agent, action, mode, purpose, detail])
    recommended = normalize_score(data.get('recommended_score'))

    if not human_rights:
        cap = 0
    elif completeness == 'absent' and count == 0:
        cap = 0
    elif completeness == 'insufficient' and count <= 2:
        cap = 40
    elif completeness == 'partial' and count <= 3:
        cap = 80
    elif count >= 4:
        if (
            count == 5
            and detail
            and linked
            and action_quality == 'clear'
            and feasibility in {'high', 'medium'}
            and agent_type == 'specific'
        ):
            cap = 200
        elif count == 5:
            cap = 160
        else:
            cap = 120
    else:
        cap = 120

    if recommended in VALID_SCORES:
        cap = min(cap, recommended)

    return cap if cap in VALID_SCORES else None


# ---------------------------------------------------------------------------
# Cascata de correção (C2 primeiro)
# ---------------------------------------------------------------------------


def _nullified(code: str, c2_justification: str) -> CompetencyResult:
    return CompetencyResult(
        code=code,
        score=0,
        status='nullified_by_c2',
        justification=(
            'Competência anulada: C2 recebeu nota 0, anulando toda a redação conforme '
            'regras do ENEM. Motivo da C2: ' + (c2_justification or 'não informado.')
        ),
    )


def run_cascade(
    essay: Essay, provider: str, model: str, model_label: str
) -> CorrectionResult:
    result = CorrectionResult(model_label=model_label, model_id=model, essay=essay)

    if RAG_ENABLED and _RETRIEVER is not None:
        import uuid

        own_id = str(uuid.uuid5(uuid.NAMESPACE_URL, Path(essay.filename).stem))
        try:
            essay.rag_references = _RETRIEVER.retrieve(
                essay.essay_text, essay.theme, exclude_ids=[own_id]
            )
            if essay.rag_references:
                log.info(
                    '  [RAG] %d referência(s) injetada(s).', len(essay.rag_references)
                )
            else:
                log.info('  [RAG] nenhuma referência do mesmo tema — sem injeção.')
        except Exception as e:
            log.warning('  [RAG] indisponível, corrigindo sem RAG: %s', e)
            essay.rag_references = []

    log.info('  [C2] Avaliando...')
    try:
        c2 = evaluate_c2(essay, provider, model)
    except Exception as e:
        result.error = f'Erro em C2: {e}'
        log.error('  Erro em C2: %s', e)
        return result

    result.c2 = c2

    if c2.status == 'evaluated' and c2.score == 0:
        log.info('  C2 = 0 → anulando redação completa.')
        result.c1 = _nullified('C1', c2.justification)
        result.c3 = _nullified('C3', c2.justification)
        result.c4 = _nullified('C4', c2.justification)
        result.c5 = _nullified('C5', c2.justification)
        return result

    for code, func in [
        ('C1', evaluate_c1),
        ('C3', evaluate_c3),
        ('C4', evaluate_c4),
        ('C5', evaluate_c5),
    ]:
        log.info('  [%s] Avaliando...', code)
        try:
            res = func(essay, provider, model)  # type: ignore[operator]
            setattr(result, code.lower(), res)
            log.info('  [%s] score=%s status=%s', code, res.score, res.status)
        except Exception as e:
            log.error('  Erro em %s: %s', code, e)
            setattr(
                result,
                code.lower(),
                CompetencyResult(
                    code=code,
                    score=None,
                    status='error',
                    justification=f'Erro durante avaliação: {e}',
                ),
            )

    return result


# ---------------------------------------------------------------------------
# Geração do Excel
# ---------------------------------------------------------------------------


def write_excel(results: list[CorrectionResult], output_path: Path) -> None:
    try:
        import openpyxl  # type: ignore[import-not-found]
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        raise ImportError(
            "Pacote 'openpyxl' não instalado. Execute: pip install openpyxl"
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Correções'

    headers = [
        'Modelo',
        'ID do Modelo',
        'Arquivo',
        'Tema',
        'Nota Esperada (Total)',
        'Nota Recebida (Total)',
        'Desvio (%)',
        'Esperada C1',
        'Recebida C1',
        'Esperada C2',
        'Recebida C2',
        'Esperada C3',
        'Recebida C3',
        'Esperada C4',
        'Recebida C4',
        'Esperada C5',
        'Recebida C5',
        'Status C1',
        'Status C2',
        'Status C3',
        'Status C4',
        'Status C5',
        'Tokens Entrada',
        'Tokens Saída',
        'Tokens Total',
        'Custo Entrada (USD)',
        'Custo Saída (USD)',
        'Custo Total (USD)',
        'Erro',
    ]

    header_fill = PatternFill('solid', fgColor='1F4E79')
    header_font = Font(color='FFFFFF', bold=True)
    center = Alignment(horizontal='center', vertical='center', wrap_text=True)
    thin = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center
        cell.border = thin

    ws.row_dimensions[1].height = 30

    good_fill = PatternFill('solid', fgColor='C6EFCE')
    bad_fill = PatternFill('solid', fgColor='FFC7CE')
    warn_fill = PatternFill('solid', fgColor='FFEB9C')

    for row_idx, r in enumerate(results, 2):
        e = r.essay
        total_received = r.total
        total_expected = e.expected_total

        if total_expected is not None and total_received is not None:
            deviation = round(abs(total_received - total_expected) / 1000 * 100, 1)
        else:
            deviation = None

        def score_val(comp: CompetencyResult | None) -> int | None:
            return comp.score if comp else None

        def status_val(comp: CompetencyResult | None) -> str:
            return comp.status if comp else '—'

        t = r.total_tokens
        c_in, c_out, c_total = r.cost()

        row = [
            r.model_label,
            r.model_id,
            e.filename,
            e.theme,
            total_expected,
            total_received,
            f'{deviation}%' if deviation is not None else '—',
            e.expected_c1,
            score_val(r.c1),
            e.expected_c2,
            score_val(r.c2),
            e.expected_c3,
            score_val(r.c3),
            e.expected_c4,
            score_val(r.c4),
            e.expected_c5,
            score_val(r.c5),
            status_val(r.c1),
            status_val(r.c2),
            status_val(r.c3),
            status_val(r.c4),
            status_val(r.c5),
            t.input_tokens,
            t.output_tokens,
            t.total,
            round(c_in, 6),
            round(c_out, 6),
            round(c_total, 6),
            r.error or '',
        ]

        for col, val in enumerate(row, 1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            cell.alignment = Alignment(
                horizontal='center', vertical='center', wrap_text=True
            )
            cell.border = thin

        # Colorir coluna de desvio (col 7, após a nova col "ID do Modelo")
        dev_cell = ws.cell(row=row_idx, column=7)
        if deviation is not None:
            if deviation <= 10:
                dev_cell.fill = good_fill
            elif deviation <= 20:
                dev_cell.fill = warn_fill
            else:
                dev_cell.fill = bad_fill

        # Colorir pares esperado/recebido por competência (deslocados +1)
        comp_pairs = [(8, 9), (10, 11), (12, 13), (14, 15), (16, 17)]
        for exp_col, rec_col in comp_pairs:
            exp_v = ws.cell(row=row_idx, column=exp_col).value
            rec_v = ws.cell(row=row_idx, column=rec_col).value
            if exp_v is not None and rec_v is not None:
                diff = abs(rec_v - exp_v)
                fill = (
                    good_fill if diff == 0 else (warn_fill if diff <= 40 else bad_fill)
                )
                ws.cell(row=row_idx, column=rec_col).fill = fill

    # Larguras de coluna
    col_widths = [
        12,
        22,
        25,
        40,
        18,
        18,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        14,
        14,
        14,
        14,
        14,
        14,
        14,
        14,
        16,
        16,
        16,
        30,
    ]
    for col, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width

    ws.freeze_panes = 'A2'

    # Aba de justificativas
    ws2 = wb.create_sheet('Justificativas')
    ws2.append(
        [
            'Modelo',
            'ID do Modelo',
            'Arquivo',
            'Competência',
            'Score',
            'Status',
            'Tokens Entrada',
            'Tokens Saída',
            'Tokens Total',
            'Justificativa',
            'Detalhes',
        ]
    )
    for r in results:
        for code, comp in [
            ('C1', r.c1),
            ('C2', r.c2),
            ('C3', r.c3),
            ('C4', r.c4),
            ('C5', r.c5),
        ]:
            if comp:
                ws2.append(
                    [
                        r.model_label,
                        r.model_id,
                        r.essay.filename,
                        code,
                        comp.score,
                        comp.status,
                        comp.tokens.input_tokens,
                        comp.tokens.output_tokens,
                        comp.tokens.total,
                        comp.justification,
                        ' | '.join(comp.details),
                    ]
                )
    for col in range(1, 10):
        ws2.column_dimensions[get_column_letter(col)].width = 16
    ws2.column_dimensions['J'].width = 80
    ws2.column_dimensions['K'].width = 60

    # Aba de tokens por competência
    ws3 = wb.create_sheet('Tokens por Competência')

    token_headers = [
        'Modelo',
        'ID do Modelo',
        'Arquivo',
        'Entrada C1',
        'Saída C1',
        'Total C1',
        'Entrada C2',
        'Saída C2',
        'Total C2',
        'Entrada C3',
        'Saída C3',
        'Total C3',
        'Entrada C4',
        'Saída C4',
        'Total C4',
        'Entrada C5',
        'Saída C5',
        'Total C5',
        'Total Entrada',
        'Total Saída',
        'Total Geral',
    ]
    for col, h in enumerate(token_headers, 1):
        cell = ws3.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center
        cell.border = thin

    ws3.row_dimensions[1].height = 30

    token_fill = PatternFill('solid', fgColor='E2EFDA')  # verde claro
    subtotal_fill = PatternFill('solid', fgColor='BDD7EE')  # azul claro

    for row_idx, r in enumerate(results, 2):

        def tk(comp: CompetencyResult | None) -> tuple[int, int, int]:
            if comp:
                return (
                    comp.tokens.input_tokens,
                    comp.tokens.output_tokens,
                    comp.tokens.total,
                )
            return 0, 0, 0

        t = r.total_tokens
        c1i, c1o, c1t = tk(r.c1)
        c2i, c2o, c2t = tk(r.c2)
        c3i, c3o, c3t = tk(r.c3)
        c4i, c4o, c4t = tk(r.c4)
        c5i, c5o, c5t = tk(r.c5)

        token_row = [
            r.model_label,
            r.model_id,
            r.essay.filename,
            c1i,
            c1o,
            c1t,
            c2i,
            c2o,
            c2t,
            c3i,
            c3o,
            c3t,
            c4i,
            c4o,
            c4t,
            c5i,
            c5o,
            c5t,
            t.input_tokens,
            t.output_tokens,
            t.total,
        ]

        for col, val in enumerate(token_row, 1):
            cell = ws3.cell(row=row_idx, column=col, value=val)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin
            # Colunas de total por competência (6, 9, 12, 15, 18)
            if col in {6, 9, 12, 15, 18}:
                cell.fill = token_fill
            # Colunas de total geral (19, 20, 21)
            elif col in {19, 20, 21}:
                cell.fill = subtotal_fill
                cell.font = Font(bold=True)

    token_col_widths = [
        12,
        22,
        25,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        12,
        14,
        14,
        14,
    ]
    for col, width in enumerate(token_col_widths, 1):
        ws3.column_dimensions[get_column_letter(col)].width = width

    ws3.freeze_panes = 'D2'

    wb.save(output_path)
    log.info('Excel salvo em: %s', output_path)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    global RAG_ENABLED, _RETRIEVER

    import argparse

    parser = argparse.ArgumentParser(description='Corretor de Redações ENEM via IA')
    parser.add_argument(
        '--rag',
        dest='rag',
        action='store_true',
        help='Injeta referências humanas do mesmo tema (RAG) antes de cada nota.',
    )
    parser.add_argument(
        '--no-rag',
        dest='rag',
        action='store_false',
        help='Desliga a RAG (padrão).',
    )
    parser.set_defaults(rag=False)
    args = parser.parse_args()

    log.info('=' * 60)
    log.info('Corretor de Redações ENEM via IA')
    log.info('=' * 60)

    if args.rag:
        log.info('RAG: ligada — construindo retriever (Qdrant + BGE-m3)...')
        try:
            _RETRIEVER = build_harness_retriever()
            RAG_ENABLED = True
        except Exception as e:
            log.warning('RAG indisponível (%s) — seguindo sem RAG.', e)
            RAG_ENABLED = False
    else:
        log.info('RAG: desligada (use --rag para ligar).')

    # Validação de chaves
    if not GEMINI_API_KEY and GEMINI_MODELS:
        log.warning('GEMINI_API_KEY não configurada — modelos Gemini serão ignorados.')
    if not OPENAI_API_KEY and OPENAI_MODELS:
        log.warning('OPENAI_API_KEY não configurada — modelos OpenAI serão ignorados.')

    # Leitura dos arquivos de entrada
    essay_files = sorted(INPUT_DIR.glob('*.txt'))
    if not essay_files:
        log.error('Nenhum arquivo .txt encontrado em: %s', INPUT_DIR)
        sys.exit(1)

    essays: list[Essay] = []
    for path in essay_files:
        log.info('Carregando: %s', path.name)
        try:
            essays.append(parse_essay_file(path))
        except Exception as e:
            log.error('Erro ao carregar %s: %s', path.name, e)

    if not essays:
        log.error('Nenhuma redação carregada com sucesso.')
        sys.exit(1)

    # Montar lista de modelos a executar: (provider, model_id, label)
    models_to_run: list[tuple[str, str, str]] = []

    if GEMINI_API_KEY:
        for idx, m in enumerate(GEMINI_MODELS, 1):
            models_to_run.append(('gemini', m, f'Gemini_{idx}'))

    if OPENAI_API_KEY:
        for idx, m in enumerate(OPENAI_MODELS, 1):
            models_to_run.append(('openai', m, f'OpenAI_{idx}'))

    if not models_to_run:
        log.error('Nenhum modelo configurado com chave de API válida.')
        sys.exit(1)

    log.info('Modelos: %s', [label for _, _, label in models_to_run])
    log.info(
        'Redações: %d | Modelos: %d | Total de correções: %d',
        len(essays),
        len(models_to_run),
        len(essays) * len(models_to_run),
    )
    log.info('=' * 60)

    all_results: list[CorrectionResult] = []

    for essay in essays:
        log.info('\nRedação: %s | Tema: %s', essay.filename, essay.theme[:60])
        for provider, model, label in models_to_run:
            log.info(' Modelo: %s (%s)', label, model)
            result = run_cascade(essay, provider, model, label)
            all_results.append(result)
            log.info(
                ' Total recebido: %s | Esperado: %s', result.total, essay.expected_total
            )

    log.info('\n' + '=' * 60)
    log.info('Gerando Excel...')
    write_excel(all_results, OUTPUT_FILE)
    log.info('Concluído! Arquivo: %s', OUTPUT_FILE)

    # Sumário no terminal
    log.info('\n--- SUMÁRIO ---')
    for r in all_results:
        dev = ''
        if r.total is not None and r.essay.expected_total is not None:
            d = abs(r.total - r.essay.expected_total) / 1000 * 100
            dev = f' | Desvio: {d:.1f}%'
        log.info('[%s] %s → Total: %s%s', r.model_label, r.essay.filename, r.total, dev)


if __name__ == '__main__':
    main()
