import sys
import uuid
from datetime import date

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.axis import Axis
from app.models.enums import CompetencyCode, UserRole, UserStatus
from app.models.prompt import Prompt
from app.models.theme import MotivationalText, Theme, ThemeAxis
from app.models.user import User

AXIS_ID = uuid.UUID('11111111-0000-0000-0000-000000000001')
THEME_ID = uuid.UUID('22222222-0000-0000-0000-000000000001')
AXIS_INFANCIA_ID = uuid.UUID('11111111-0000-0000-0000-000000000002')
THEME_ADULTIZACAO_ID = uuid.UUID('22222222-0000-0000-0000-000000000002')
STUDENT_ID = uuid.UUID('33333333-0000-0000-0000-000000000001')
TEACHER_ID = uuid.UUID('33333333-0000-0000-0000-000000000002')
STAFF_ID = uuid.UUID('33333333-0000-0000-0000-000000000003')
PROMPT_C1_ID = uuid.UUID('55555555-0000-0000-0000-000000000001')
PROMPT_C2_ID = uuid.UUID('55555555-0000-0000-0000-000000000002')
PROMPT_C3_ID = uuid.UUID('55555555-0000-0000-0000-000000000003')
PROMPT_C4_ID = uuid.UUID('55555555-0000-0000-0000-000000000004')
PROMPT_C5_ID = uuid.UUID('55555555-0000-0000-0000-000000000005')

# Laura — aluno real para visualização no frontend
LAURA_ID = uuid.UUID('6ef077ab-017c-43cd-b3b5-029e5a2dd39e')

ESSAY_TEXT = (
    'Em sua obra "Ensaio sobre a cegueira", o escritor português José Saramago descreve '
    'uma cidade fictícia, na qual, paulatinamente, por conta de uma epidemia, as pessoas '
    'vão ficando cegas. Na trama, o autor usa dessa alegoria para criticar a falta de '
    'altruísmo e cooperação no mundo contemporâneo, em que os indivíduos se preocupam '
    'cada vez menos com o bem-estar coletivo. Ao transpor a ficção e analisar a atual '
    'conjuntura brasileira, percebe-se que a obra exemplifica a realidade vivenciada no '
    'país, uma vez que os avanços acerca do uso da inteligência artificial na sociedade '
    'contemporânea representam um problema que não recebe a devida atenção no território '
    'nacional. Nesse contexto, deve-se analisar como a negligência estatal e o uso '
    'excessivo de tecnologias impulsionam tal problemática com o intuito de solucionar '
    'e de que forma ela pode ser solucionada.\n'
    'Diante desse cenário, nota-se a inoperância governamental como o fator agravante da '
    'negligência estatal no Brasil. De acordo com o geógrafo Milton Santos, em seu texto '
    '"As Cidadanias Mutiladas", a cidadania atinge a plenitude de sua eficácia quando os '
    'direitos do corpo social, em sua totalidade, são homogeneamente desfrutados. Todavia, '
    'nesse contexto hodierno, a passividade do estado distancia a população menos '
    'favorecida dos direitos constitucionalmente garantidos, à medida que com o avanço '
    'das tecnologias muitas pessoas acabam perdendo seus empregos. Dessa forma, enquanto '
    'a máquina pública negligenciar suas responsabilidades o problema perdurará e os '
    'direitos dos cidadãos continuarão a ser mutilados de forma sistemática.\n'
    'Ressalta-se, ademais, que o uso excessivo das tecnologias potencializa esse cenário. '
    'Nesse viés, segundo dados do Instituto Brasileiro de Geografia e Estatística (IBGE), '
    'um dos avanços notáveis é a aplicação da inteligência artificial na geração de '
    'conteúdos e imagens, com tecnologias como chat GPT e o DALL-E Revolucionando a '
    'interação humana e a criação visual. Em decorrência disso, mantém-se o quadro de '
    'ausência de ações sociais efetiva no que tange a reversão desse contexto, '
    'fragilizando, com isso, a cidadania plena do país.\n'
    'Dessa forma, é imprescindível combater o uso excessivo de tecnologias, visto que é '
    'uma das causas fundamentais do problema. Diante do exposto, denota-se a urgência de '
    'propostas governamentais que alterem esse quadro. Portanto, cabe ao Estado, em sua '
    'função de promotor do bem-estar social, promover ações e leis mediante ao acesso de '
    'poder. Tal ação terá como finalidade controlar o uso de inteligência artificial e '
    'promover a solução de tal problemática. Assim, à luz da perspectiva de Saramago, '
    'será possível mitigar a cegueira moral que permeia a questão.'
)

MOTIVATIONAL_TEXT_1_TITLE = 'O que é Inteligência Artificial?'
MOTIVATIONAL_TEXT_1 = (
    'A inteligência artificial é um ramo das ciências da computação que busca construir '
    'mecanismos, físicos ou digitais, que simulem a capacidade humana de pensar e de '
    'tomar decisões. Para o criador do termo, John McCarthy, a definição de IA é '
    '"a ciência e engenharia de produzir sistemas inteligentes".\n'
    'Esses sistemas se alimentam basicamente de dados, aprendem com eles e vão se '
    'ajustando a cada entrada de novos dados. Com a inteligência artificial, os '
    'computadores são treinados para cumprir tarefas específicas — antes feitas por '
    'humanos —, ou podem até mesmo tentar achar novas soluções a partir do '
    'reconhecimento de um padrão nos dados.\n'
    'Esse é um grande ponto de virada da inteligência artificial nos dias de hoje, pois '
    'progressivamente, as IAs têm maior capacidade de "auto-aprendizado".\n'
    'Para o mundo dos negócios, a inteligência artificial pode cortar caminhos e otimizar '
    'processos de maneira revolucionária. A IA pode absorver grandes quantidades de '
    'informação e deduzir resultados sem intervenção humana.'
)

MOTIVATIONAL_TEXT_3_TITLE = 'Inteligência Artificial é um tema polêmico'
MOTIVATIONAL_TEXT_3 = (
    'Inteligência Artificial é um tema polêmico. Em meio ao desenvolvimento de sistemas '
    'capazes de assumir tarefas cada vez mais sofisticadas e de melhorar com a prática, '
    'surgem diversas dúvidas. Para o pesquisador Álvaro Machado Dias, da Universidade '
    'Federal de São Paulo (Unifesp), sem a vantagem de milhões de anos de evolução, sem '
    'emoções nem empatia verdadeiras, as máquinas não serão capazes de pensar como nós.\n'
    '"Daqui a 7 ou 10 anos, teremos uma quantidade de algoritmos suficiente para '
    'começarmos a sentir o impacto social da automação no mundo", diz Álvaro. As mudanças '
    'acontecem em ritmo mais acelerado do que em revoluções anteriores — e talvez não '
    'haja tempo para que grandes parcelas da população aprendam novas profissões. "Talvez '
    'tenhamos a proliferação de algoritmos capazes de ocupar o papel de pessoas na esfera '
    'produtiva com mais velocidade do que as pessoas conseguem reinventar seus empregos. '
    'Se isso for verdade, podemos ter um aumento irreversível de desemprego e '
    'desigualdade", conclui ele.'
)

MOTIVATIONAL_TEXT_4_TITLE = 'De greve dos atores à campanha com Elis Regina'
MOTIVATIONAL_TEXT_4 = (
    'Por muito tempo a inteligência artificial ficou restrita às obras de ficção '
    'científica, muitas vezes assumindo função de antagonista. Do computador de bordo '
    'HAL 9000 de "2001: uma odisseia no espaço" (1968), passando pelos replicantes de '
    '"Blade Runner — O caçador de androides" (1982) até chegar na criação de um universo '
    'artificial em "Matrix" (1999), a sétima arte explorou o potencial destrutivo da IA '
    'em inúmeras produções. Hoje, a inteligência artificial volta à pauta em Hollywood. '
    'Mas do lado de trás das câmeras.\n'
    'O tema é ponto central das greves de roteiristas e atores nos Estados Unidos. Os '
    'dois sindicatos não entraram em acordo com a Aliança de Produtores de Cinema e '
    'Televisão (AMPTP) para a renovação de seus contratos. Com direito a cartazes de '
    '"apenas roteiristas humanos" espalhados em protestos pelas ruas de Los Angeles, os '
    'roteiristas exigem um maior controle no uso de IA na produção de textos, enquanto '
    'que os atores defendem uma regulação mais transparente da técnica.'
)

ADULTIZACAO_TEXT_1_TITLE = 'Texto I — A adultização e seus fatores'
ADULTIZACAO_TEXT_1 = (
    'A adultização é um fenômeno em ascensão, que acontece quando crianças são incentivadas, '
    'intencionalmente ou não, a adotarem preocupações, responsabilidades e até mesmo comportamentos adultos. '
    'Esse processo pode ser sutil, manifestando-se na forma como elas se vestem, nos brinquedos e nas '
    'atividades que lhes são propostas, no que consomem, ou mais explícito, como quando assumem '
    'responsabilidades domésticas excessivas ou são expostas a conteúdos impróprios para sua idade.\n'
    'Existem diversos fatores que contribuem para a adultização. Muitas vezes, os apelos da mídia e da '
    'indústria da moda impulsionam essa tendência, criando uma imagem de que ser "adulto" é sinônimo de ser '
    'atraente ou bem-sucedido. As redes sociais também desempenham um papel significativo, pois as crianças '
    'observam e, em grande medida, imitam os comportamentos dos influenciadores que, apesar de jovens, exibem '
    'uma vida adulta bem-sucedida.\n'
    'Os riscos e as consequências da adultização são diversos, entre os quais a ansiedade, a depressão e a '
    'baixa autoestima. Isso ocorre porque elas podem sentir-se pressionadas a atender a expectativas que estão '
    'além de suas capacidades emocionais e cognitivas. A pressão para se comportar de maneira adulta pode '
    'privá-las da oportunidade de viverem uma infância plena, o que é essencial para um desenvolvimento '
    'saudável. O mais grave é que a adultização pode levar a uma sexualização precoce e, por sua vez, '
    'lamentavelmente, à gravidez. Isso não apenas coloca as crianças em risco de exploração e abuso, como '
    'também pode distorcer sua compreensão das relações saudáveis e do consentimento. Seleção e vigilância '
    'à programação e aos sites a que crianças têm acesso são o primeiro passo para evitar-se a adultização.\n'
    'Gislaine Buosi, advogada'
)

ADULTIZACAO_TEXT_2_TITLE = 'Texto III — O que fazer para atenuar esse quadro?'
ADULTIZACAO_TEXT_2 = (
    'Sobre a adultização: mas o que fazer para atenuar esse quadro, uma vez que a vida agitada de muitos '
    'pais e responsáveis quase sempre compromete os momentos de atenção e conversas que deveriam ser '
    'dedicados exclusivamente aos pequenos? De acordo com a profissional de Recursos Humanos com formação '
    'em Psicologia, Jéssica Cardoso, os pais podem abordar esse tema por meio de diálogos que mostrem às '
    'crianças como é importante e bom aproveitar a infância, já que existe tempo para cada período da nossa '
    'vida, e que não precisamos antecipar nada, pois logo a fase adulta chegará.\n'
    '"Também é importante proporcionar um ambiente que estimule brincadeiras e tudo o que o universo '
    'infantil tem de bom a oferecer, como filmes, histórias e jogos. Vivenciar esses momentos com os '
    'pequenos pode ser ainda mais especial, pois participamos de cada etapa do seu desenvolvimento gerando '
    'conexão e boas memórias", recomenda.\n'
    'Em pesquisa realizada pela Consulta Brasil, 66% das crianças entre 9 e 17 anos declararam ter começado '
    'a usar redes sociais antes dos 12 anos, inclusive mentindo sobre a idade para ter acesso a um perfil. '
    'Uma mãe que preferiu não se identificar disse que só descobriu que sua filha tinha uma conta em uma '
    'rede social porque a mãe de uma outra aluna comentou com ela sobre uma postagem. "Como trabalho muito, '
    'pois sou pai e mãe dos meus filhos, acabo realmente deixando a desejar no quesito acompanhamento quanto '
    'ao uso da internet no celular", reconhece. Se por um lado as crianças fazem uso dos conteúdos da '
    'internet, muitas vezes escondidas dos pais, para 51% dos entrevistados pela Consulta Brasil, os '
    'adolescentes se abrem mais na grande rede do que com os pais. Segundo Márcio Gonçalves, cabe não '
    'somente aos professores, "mas também aos pais, ensinar aos filhos como interpretar as mensagens e '
    'conteúdos lançados nas mídias".\n'
    'Disponível em: https://www.appai.org.br/appai-educacao'
)

ADULTIZACAO_TEXT_3_TITLE = 'Vídeo de apoio — Adultização Infantil'
ADULTIZACAO_TEXT_3 = (
    'Vídeo de apoio disponível em: https://www.youtube.com/watch?v=DnqSdQeOrTc\n\n'
    'O vídeo aborda os impactos da era digital na infância e adolescência, discutindo como plataformas '
    'de redes sociais, aplicativos de entretenimento e a exposição precoce a conteúdos adultos '
    'contribuem para o fenômeno da adultização. Especialistas em desenvolvimento infantil e psicologia '
    'debatem estratégias de proteção, o papel da família na mediação do uso de tecnologia e a '
    'responsabilidade das plataformas digitais na criação de ambientes seguros para crianças e '
    'adolescentes. O material também apresenta dados sobre o tempo médio de uso de telas por crianças '
    'brasileiras e as consequências emocionais e sociais desse consumo excessivo.'
)

C1_PROMPT_CONTENT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 1: Domínio da modalidade escrita formal da Língua Portuguesa.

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

C2_PROMPT_CONTENT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 2: Compreender a proposta de redação e aplicar conceitos das várias áreas de conhecimento para desenvolver o tema, dentro dos limites estruturais do texto dissertativo-argumentativo em prosa.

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

C3_PROMPT_CONTENT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 3: Selecionar, relacionar, organizar e interpretar informações, fatos, opiniões e argumentos em defesa de um ponto de vista.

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

C4_PROMPT_CONTENT = """Você é um corretor especialista em redações do ENEM, responsável por avaliar exclusivamente a Competência 4: Conhecimento dos mecanismos linguísticos necessários para a construção da argumentação.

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

C5_PROMPT_CONTENT = """Você é um avaliador de alta performance do ENEM, especialista na grade de correção do INEP para a Competência 5. Sua tarefa é realizar uma análise pericial da proposta de intervenção.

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

PROMPT_SEED_DATA = {
    CompetencyCode.C1: {
        'id': PROMPT_C1_ID,
        'title': 'Avaliador Competência 1 — Norma Padrão',
        'content': C1_PROMPT_CONTENT,
    },
    CompetencyCode.C2: {
        'id': PROMPT_C2_ID,
        'title': 'Avaliador Competência 2 — Tema e Repertório',
        'content': C2_PROMPT_CONTENT,
    },
    CompetencyCode.C3: {
        'id': PROMPT_C3_ID,
        'title': 'Avaliador Competência 3 — Argumentação',
        'content': C3_PROMPT_CONTENT,
    },
    CompetencyCode.C4: {
        'id': PROMPT_C4_ID,
        'title': 'Avaliador Competência 4 — Coesão',
        'content': C4_PROMPT_CONTENT,
    },
    CompetencyCode.C5: {
        'id': PROMPT_C5_ID,
        'title': 'Avaliador Competência 5 — Intervenção',
        'content': C5_PROMPT_CONTENT,
    },
}


def seed_axis(db: Session) -> Axis:
    existing = db.query(Axis).filter(Axis.id == AXIS_ID).first()
    if existing:
        return existing
    axis = Axis(id=AXIS_ID, title='Tecnologia e Inovação')
    db.add(axis)
    db.commit()
    db.refresh(axis)
    return axis


def seed_theme(db: Session) -> Theme:
    existing = db.query(Theme).filter(Theme.id == THEME_ID).first()
    if existing:
        existing.title = 'Os avanços acerca do uso da inteligência artificial na sociedade contemporânea'
        existing.week_number = 2
        existing.release_date = date(2026, 1, 1)
        existing.due_date = date(2026, 12, 31)
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    theme = Theme(
        id=THEME_ID,
        title='Os avanços acerca do uso da inteligência artificial na sociedade contemporânea',
        week_number=2,
        release_date=date(2026, 1, 1),
        due_date=date(2026, 12, 31),
        is_active=True,
    )
    db.add(theme)
    db.commit()
    db.refresh(theme)
    return theme


def seed_theme_axis(db: Session) -> None:
    existing = (
        db.query(ThemeAxis)
        .filter(ThemeAxis.theme_id == THEME_ID, ThemeAxis.axis_id == AXIS_ID)
        .first()
    )
    if existing:
        return
    db.add(ThemeAxis(theme_id=THEME_ID, axis_id=AXIS_ID))
    db.commit()


def seed_motivational_texts(db: Session) -> None:
    existing_count = (
        db.query(MotivationalText).filter(MotivationalText.theme_id == THEME_ID).count()
    )
    if existing_count >= 3:
        return

    texts = [
        MotivationalText(
            theme_id=THEME_ID,
            title=MOTIVATIONAL_TEXT_1_TITLE,
            content=MOTIVATIONAL_TEXT_1,
        ),
        MotivationalText(
            theme_id=THEME_ID,
            title=MOTIVATIONAL_TEXT_3_TITLE,
            content=MOTIVATIONAL_TEXT_3,
        ),
        MotivationalText(
            theme_id=THEME_ID,
            title=MOTIVATIONAL_TEXT_4_TITLE,
            content=MOTIVATIONAL_TEXT_4,
        ),
    ]
    db.add_all(texts)
    db.commit()


def seed_staff_user(db: Session) -> User:
    staff = db.query(User).filter(User.id == STAFF_ID).first()
    if not staff:
        staff = User(
            id=STAFF_ID,
            name='Funcionario Teste',
            email='funcionario@redanubo.com',
            password=hash_password('Senha@123'),
            role=UserRole.STAFF,
            status=UserStatus.ACTIVE,
        )
        db.add(staff)
        db.commit()
        db.refresh(staff)
    return staff


def seed_users(db: Session) -> tuple[User, User]:
    student = db.query(User).filter(User.id == STUDENT_ID).first()
    if not student:
        student = User(
            id=STUDENT_ID,
            name='Aluno Teste',
            email='aluno@redanubo.com',
            password=hash_password('Senha@123'),
            role=UserRole.STUDENT,
            status=UserStatus.ACTIVE,
        )
        db.add(student)

    teacher = db.query(User).filter(User.id == TEACHER_ID).first()
    if not teacher:
        teacher = User(
            id=TEACHER_ID,
            name='Professor Teste',
            email='professor@redanubo.com',
            password=hash_password('Senha@123'),
            role=UserRole.TEACHER,
            status=UserStatus.ACTIVE,
        )
        db.add(teacher)

    db.commit()
    db.refresh(student)
    db.refresh(teacher)
    return student, teacher


def seed_prompts(db: Session) -> list[Prompt]:
    touched_prompts: list[Prompt] = []

    for competency_code, seed_data in PROMPT_SEED_DATA.items():
        active_prompt = (
            db.query(Prompt)
            .filter(
                Prompt.competency_code == competency_code,
                Prompt.is_active.is_(True),
            )
            .first()
        )
        if active_prompt:
            continue

        latest_prompt = (
            db.query(Prompt)
            .filter(Prompt.competency_code == competency_code)
            .order_by(Prompt.version.desc(), Prompt.created_at.desc())
            .first()
        )

        if latest_prompt:
            latest_prompt.is_active = True
            touched_prompts.append(latest_prompt)
            continue

        prompt = Prompt(
            id=seed_data['id'],
            competency_code=competency_code,
            title=seed_data['title'],
            content=seed_data['content'],
            version=1,
            is_active=True,
        )
        db.add(prompt)
        touched_prompts.append(prompt)

    if touched_prompts:
        db.commit()
        for prompt in touched_prompts:
            db.refresh(prompt)

    return touched_prompts


def seed_prompt_c2(db: Session) -> Prompt:
    existing = db.query(Prompt).filter(Prompt.id == PROMPT_C2_ID).first()
    if existing:
        existing.competency_code = CompetencyCode.C2
        existing.title = 'Avaliador Competência 2 — Tema e Repertório'
        existing.content = C2_PROMPT_CONTENT
        existing.version = max(existing.version or 1, 2)
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    prompt = Prompt(
        id=PROMPT_C2_ID,
        competency_code=CompetencyCode.C2,
        title='Avaliador Competência 2 — Tema e Repertório',
        content=C2_PROMPT_CONTENT,
        version=1,
        is_active=True,
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return prompt


def seed_prompt_c4(db: Session) -> Prompt:
    existing = db.query(Prompt).filter(Prompt.id == PROMPT_C4_ID).first()
    if existing:
        existing.competency_code = CompetencyCode.C4
        existing.title = 'Avaliador Competência 4 — Coesão'
        existing.content = C4_PROMPT_CONTENT
        existing.version = (existing.version or 0) + 1
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    prompt = Prompt(
        id=PROMPT_C4_ID,
        competency_code=CompetencyCode.C4,
        title='Avaliador Competência 4 — Coesão',
        content=C4_PROMPT_CONTENT,
        version=1,
        is_active=True,
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return prompt


def seed_prompt_c3(db: Session) -> Prompt:
    existing = db.query(Prompt).filter(Prompt.id == PROMPT_C3_ID).first()
    if existing:
        existing.competency_code = CompetencyCode.C3
        existing.title = 'Avaliador Competência 3 — Argumentação'
        existing.content = C3_PROMPT_CONTENT
        existing.version = max(existing.version or 1, 6)
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    prompt = Prompt(
        id=PROMPT_C3_ID,
        competency_code=CompetencyCode.C3,
        title='Avaliador Competência 3 — Argumentação',
        content=C3_PROMPT_CONTENT,
        version=1,
        is_active=True,
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return prompt


def seed_prompt_c5(db: Session) -> Prompt:
    existing = db.query(Prompt).filter(Prompt.id == PROMPT_C5_ID).first()
    if existing:
        existing.competency_code = CompetencyCode.C5
        existing.title = 'Avaliador Competência 5 — Intervenção'
        existing.content = C5_PROMPT_CONTENT
        existing.version = (existing.version or 0) + 1
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    prompt = Prompt(
        id=PROMPT_C5_ID,
        competency_code=CompetencyCode.C5,
        title='Avaliador Competência 5 — Intervenção',
        content=C5_PROMPT_CONTENT,
        version=1,
        is_active=True,
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return prompt


def seed_axis_infancia(db: Session) -> Axis:
    existing = db.query(Axis).filter(Axis.id == AXIS_INFANCIA_ID).first()
    if existing:
        return existing
    axis = Axis(id=AXIS_INFANCIA_ID, title='Infância e Adolescência na Era Digital')
    db.add(axis)
    db.commit()
    db.refresh(axis)
    return axis


def seed_theme_adultizacao(db: Session) -> Theme:
    existing = db.query(Theme).filter(Theme.id == THEME_ADULTIZACAO_ID).first()
    if existing:
        existing.title = 'Adultização de crianças e adolescentes: novos desafios da infância na era digital'
        existing.week_number = 1
        existing.release_date = date(2026, 1, 1)
        existing.due_date = date(2026, 12, 31)
        existing.is_active = True
        existing.video_url = 'https://www.youtube.com/watch?v=DnqSdQeOrTc'
        db.commit()
        db.refresh(existing)
        return existing
    theme = Theme(
        id=THEME_ADULTIZACAO_ID,
        title='Adultização de crianças e adolescentes: novos desafios da infância na era digital',
        week_number=1,
        release_date=date(2026, 1, 1),
        due_date=date(2026, 12, 31),
        is_active=True,
        video_url='https://www.youtube.com/watch?v=DnqSdQeOrTc',
    )
    db.add(theme)
    db.commit()
    db.refresh(theme)
    return theme


def seed_theme_axis_adultizacao(db: Session) -> None:
    existing = (
        db.query(ThemeAxis)
        .filter(
            ThemeAxis.theme_id == THEME_ADULTIZACAO_ID,
            ThemeAxis.axis_id == AXIS_INFANCIA_ID,
        )
        .first()
    )
    if existing:
        return
    db.add(ThemeAxis(theme_id=THEME_ADULTIZACAO_ID, axis_id=AXIS_INFANCIA_ID))
    db.commit()


def seed_motivational_texts_adultizacao(db: Session) -> None:
    existing_count = (
        db.query(MotivationalText)
        .filter(MotivationalText.theme_id == THEME_ADULTIZACAO_ID)
        .count()
    )
    if existing_count >= 2:
        return

    texts = [
        MotivationalText(
            theme_id=THEME_ADULTIZACAO_ID,
            title=ADULTIZACAO_TEXT_1_TITLE,
            content=ADULTIZACAO_TEXT_1,
        ),
        MotivationalText(
            theme_id=THEME_ADULTIZACAO_ID,
            title=ADULTIZACAO_TEXT_2_TITLE,
            content=ADULTIZACAO_TEXT_2,
        ),
    ]
    db.add_all(texts)
    db.commit()


def seed_laura_user(db: Session) -> User:
    laura = db.query(User).filter(User.email == 'laura@pracaoficial.com').first()
    if not laura:
        laura = User(
            id=LAURA_ID,
            name='Laura Pontara',
            email='laura@pracaoficial.com',
            password=hash_password('Senha@123'),
            role=UserRole.STUDENT,
            status=UserStatus.ACTIVE,
        )
        db.add(laura)
        db.commit()
        db.refresh(laura)
    return laura


def run() -> None:
    db: Session = SessionLocal()
    try:
        print('Seeding axes...')
        seed_axis(db)

        print('Seeding themes...')
        seed_theme(db)

        print('Seeding theme_axes...')
        seed_theme_axis(db)

        print('Seeding motivational texts...')
        seed_motivational_texts(db)

        print('Seeding users...')
        seed_users(db)

        print('Seeding staff user...')
        seed_staff_user(db)

        print('Seeding prompts C1-C5...')
        seed_prompts(db)

        print('Seeding C2 prompt...')
        seed_prompt_c2(db)

        print('Seeding C4 prompt...')
        seed_prompt_c4(db)

        print('Seeding C3 prompt...')
        seed_prompt_c3(db)

        print('Seeding C5 prompt...')
        seed_prompt_c5(db)

        print('Seeding adultização axis...')
        seed_axis_infancia(db)

        print('Seeding adultização theme...')
        seed_theme_adultizacao(db)

        print('Seeding adultização theme_axis...')
        seed_theme_axis_adultizacao(db)

        print('Seeding adultização motivational texts...')
        seed_motivational_texts_adultizacao(db)

        print('Seeding Laura user...')
        seed_laura_user(db)

        print('Seed completed successfully.')
    except Exception as exc:
        db.rollback()
        print(f'Seed failed: {exc}', file=sys.stderr)
        raise
    finally:
        db.close()


if __name__ == '__main__':
    run()
