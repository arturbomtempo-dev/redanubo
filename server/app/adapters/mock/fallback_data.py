"""
Centralized mock/fallback data for local development and testing.

When the Gemini API is unavailable (quota exceeded, invalid key, 502 errors,
timeouts), the application falls back to these pre-defined responses so that
the full user flow can be tested end-to-end without consuming API tokens.

The fallback is all-or-nothing: the system tries the real API first for each
competency. If ANY competency agent fails, ALL competencies switch to mock
data to ensure consistency (no partial real/mock mix in a single correction).
"""

MOCK_TRANSCRIPTION = (
    'O filme francês "Lindinhas" apresenta, em sua narrativa, a história '
    'de uma garota muçulmana de 11 anos que enfrenta diversos tipos de '
    'adversidades para conseguir se manter em um grupo de dança, como a '
    'sexualização e a antecipação da maturidade. Fora do eixo '
    'cinematográfico, observa-se que, na sociedade contemporânea '
    'brasileira, o ambiente proporcionado pela internet, ainda que '
    'envolva benefícios e possibilidades, tem se mostrado espaço de '
    'maior exposição. Diante disso, faz-se necessário analisar a '
    'amplificação de comportamentos, intensificada uma vez, no meio dos '
    'meios digitais, tendo como consequência a sexualização precoce e, '
    'sobretudo, a banalização do acesso que se consome conteúdo digital '
    'inadequado.\n\n'
    'Em primeiro momento, evidencia-se o papel falho do monitoramento '
    'adequado por parte dos pais, o que contribui para a exposição de '
    'crianças e adolescentes a conteúdos prejudiciais, que muitas vezes '
    'são difundidos sem qualquer tipo de controle ou restrição. Nesse '
    'sentido, observa-se que crianças, ao terem acesso à internet, '
    'passam a ter uma vivência e um desenvolvimento distanciados da '
    'realidade adequada à sua faixa etária, o que pode gerar prejuízos '
    'emocionais e sociais. Assim, a ausência de supervisão contribui '
    'diretamente para a formação de hábitos e comportamentos '
    'incompatíveis com a infância.\n\n'
    'Ademais, é importante destacar a influência do filósofo Francis '
    'Bacon, o qual defendia que o conhecimento é poder; contudo, quando '
    'mal utilizado, esse poder pode gerar impactos negativos. Desse '
    'modo, observa-se que a exposição excessiva a informações e '
    'conteúdos digitais faz com que crianças e adolescentes '
    'internalizem padrões irreais e comportamentos inadequados, o que '
    'afeta diretamente sua construção de identidade e percepção de si '
    'mesmos.\n\n'
    'Em segundo momento, percebe-se que a proliferação de conteúdos nas '
    'redes sociais intensifica ainda mais esse cenário, visto que '
    'plataformas digitais frequentemente priorizam conteúdos '
    'sensacionalistas e de grande apelo visual, o que favorece a '
    'sexualização precoce e a adultização infantil. Dessa forma, '
    'crianças passam a consumir conteúdos que não são apropriados para '
    'sua idade, o que interfere em seu desenvolvimento psicológico e '
    'emocional, além de comprometer a construção de uma infância '
    'saudável.\n\n'
    'Destarte, medidas são necessárias para enfrentar a amplificação da '
    'exposição e a adultização como um desafio da infância na era '
    'digital. Nesse sentido, cabe ao Ministério da Educação, em '
    'parceria com as mídias e as plataformas digitais, promover '
    'campanhas educativas e regulamentar o acesso a conteúdos '
    'inapropriados e populares no Brasil. É fundamental, portanto, '
    'orientar pais e responsáveis sobre a importância do monitoramento '
    'digital, bem como incentivar o uso consciente da internet por '
    'parte das crianças e adolescentes, a fim de evitar riscos e '
    'garantir um desenvolvimento saudável. Assim, espera-se que a '
    'conduta apresentada no filme francês "Lindinhas" não seja '
    'perpetuada na realidade brasileira contemporânea.'
)


MOCK_COMPETENCY_RESULTS: dict[str, dict] = {
    'C1': {
        'score': 160,
        'justification': (
            'O texto demonstra excelente domínio da norma-padrão da '
            'língua portuguesa. A coerência sintática e a escolha '
            'lexical são adequadas ao contexto dissertativo-'
            'argumentativo, com uso correto de pontuação, concordância '
            'e regência na maior parte do texto. Há, no entanto, '
            'pequenas falhas pontuais que impedem a nota máxima, como '
            'construções que poderiam ser mais concisas e uma leve '
            'repetição de estruturas sintáticas entre parágrafos.'
        ),
        'details': [
            'Domínio consistente da norma culta ao longo do texto.',
            'Vocabulário adequado ao gênero dissertativo-argumentativo.',
            'Pontuação correta na maioria dos períodos.',
            'Pequenas falhas pontuais em construções sintáticas.',
            'Ausência de marcas de oralidade e estrangeirismos.',
            'Uso adequado de acentuação e crase.',
        ],
    },
    'C2': {
        'score': 200,
        'justification': (
            'Excelente compreensão do tema proposto, relacionando-o de '
            'forma pertinente com o filme "Lindinhas". O uso de '
            'referências socioculturais, como as ideias de Francis '
            'Bacon e a contextualização com o cenário digital '
            'brasileiro, enriquece a argumentação e demonstra '
            'capacidade de relacionar diferentes áreas do conhecimento. '
            'A abordagem do tema é completa e aprofundada, sem desvios '
            'ou superficialidades. O texto é claramente dissertativo-'
            'argumentativo, com introdução, desenvolvimento e '
            'conclusão bem definidos.'
        ),
        'details': [
            'Tema abordado com todas as palavras-chave principais.',
            'Estrutura dissertativo-argumentativa completa '
            '(intro + D1 + D2 + conclusão).',
            'Repertório sociocultural: filme "Lindinhas" (pertinente e legitimado).',
            'Repertório sociocultural: Francis Bacon (pertinente e produtivo).',
            'Tese explícita na introdução com dois eixos claros.',
            'Argumentos A1 e A2 desenvolvidos com profundidade.',
        ],
    },
    'C3': {
        'score': 160,
        'justification': (
            'A introdução apresenta o tema de forma clara e concisa, '
            'contextualizando-o com o filme "Lindinhas" e indicando a '
            'tese a ser defendida. Os parágrafos de desenvolvimento '
            'apresentam argumentos bem estruturados e com progressão '
            'de ideias, explorando as causas da adultização de '
            'crianças e adolescentes na era digital. No entanto, no '
            'primeiro parágrafo de desenvolvimento, poderia haver '
            'maior especificação dos tipos de conteúdos prejudiciais '
            '(ex.: algoritmos que recomendam conteúdos de beleza '
            'tóxica, comunidades online que incentivam autoimagem '
            'distorcida). Além disso, o texto aborda a falta de '
            'monitoramento, mas não detalha as ações (ou a falta '
            'delas) no dia a dia das famílias.'
        ),
        'details': [
            'Projeto de texto com progressão lógica clara.',
            'Introdução contextualiza com "Lindinhas" e apresenta tese.',
            'D1: argumento sobre monitoramento parental bem estruturado.',
            'D2: argumento sobre proliferação de conteúdos coerente.',
            'Falta detalhamento sobre tipos específicos de conteúdos.',
            'Conclusão retoma os argumentos e propõe intervenção.',
            'Distribuição equilibrada de linhas entre parágrafos.',
        ],
    },
    'C4': {
        'score': 160,
        'justification': (
            'Há uso eficiente de conectores e elementos de retomada. '
            'As transições entre ideias e parágrafos são naturais e '
            'adequadas ao gênero dissertativo-argumentativo. Pequenas '
            'repetições ("adultização precoce" e "crianças e '
            'adolescentes" aparecem mais de uma vez em sequência) '
            'poderiam ser substituídas por sinônimos para evitar leve '
            'redundância, mas isso não compromete a fluidez textual. '
            'Os conectivos intraparágrafos e interparágrafos são '
            'diversificados e adequados à função de cada parágrafo.'
        ),
        'details': [
            'Conectivos interparágrafos adequados: '
            '"Em primeiro momento", "Ademais", "Em segundo momento", '
            '"Destarte".',
            'Conectivos intraparágrafos presentes e diversificados.',
            'Elementos de retomada e referência bem utilizados.',
            'Leve repetição de "crianças e adolescentes" (poderia usar sinônimos).',
            'Transições suaves e lógicas entre parágrafos.',
            'Texto bem dividido em parágrafos com coesão funcional.',
        ],
    },
    'C5': {
        'score': 200,
        'justification': (
            'A proposta de intervenção apresentada é pertinente e '
            'detalhada, indicando os cinco elementos exigidos: agente '
            '(Ministério da Educação em parceria com mídias e '
            'plataformas digitais), ação (promover campanhas educativas '
            'e regulamentar o acesso), modo/meio (orientar pais e '
            'responsáveis, incentivar uso consciente), efeito (evitar '
            'riscos e garantir desenvolvimento saudável) e '
            'detalhamento (que a conduta do filme "Lindinhas" não seja '
            'perpetuada). A proposta responde aos problemas levantados '
            'nos desenvolvimentos e respeita os direitos humanos. '
            'Poderia haver maior especificação dos temas a serem '
            'abordados nas campanhas para garantir maior eficácia.'
        ),
        'details': [
            'Agente: Ministério da Educação + mídias + plataformas.',
            'Ação: campanhas educativas e regulamentação de acesso.',
            'Modo/meio: orientação a pais e incentivo ao uso consciente.',
            'Efeito: evitar riscos e garantir desenvolvimento saudável.',
            'Detalhamento: referência ao filme "Lindinhas" como exemplo.',
            'Proposta viável e conectada aos argumentos do texto.',
            'Respeita os direitos humanos.',
        ],
    },
}
