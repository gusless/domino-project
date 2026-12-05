from pathlib import Path
import re
import json
from decimal import Decimal, ROUND_HALF_UP
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentation'/'Guia_de_estudo_e_apresentacao_Domino.docx'
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for name in ('Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Header','Footer','List Bullet','List Number'):
 st=doc.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
 st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'Times New Roman')
 for key in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):
  st.element.get_or_add_rPr().get_or_add_rFonts().attrib.pop(qn('w:'+key),None)
doc.styles['Normal'].font.size=Pt(12)
doc.styles['Normal'].paragraph_format.line_spacing=1.1
doc.styles['Normal'].paragraph_format.space_after=Pt(6)
for name,size in (('Title',18),('Heading 1',15),('Heading 2',12),('Heading 3',12)):
 st=doc.styles[name];st.font.size=Pt(size);st.font.bold=True
 st.paragraph_format.keep_with_next=True
 st.paragraph_format.space_before=Pt(12 if name=='Heading 1' else 6)
 st.paragraph_format.space_after=Pt(6)
for b in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):b.set(qn('w:val'),'nil')
header=sec.header.paragraphs[0];header.text='DOMINÓ — GUIA DE ESTUDO E APRESENTAÇÃO';header.style=doc.styles['Header']
header.runs[0].font.size=Pt(9)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
doc.core_properties.title='Dominó: guia de estudo e apresentação'
doc.core_properties.subject='Falas por slide, fundamentos e perguntas do professor'
doc.core_properties.author='Filipe Bandeira'
doc.core_properties.keywords='Dominó, Minimax, Alfa-Beta, Max-n, Monte Carlo, apresentação'

def p(text='',bold=False,style=None):
 q=doc.add_paragraph(style=style);q.add_run(text).bold=bold;return q
def h(text,level=2):return doc.add_heading(text,level)
def page(title):doc.add_page_break();h(title,1)
def label(title,text):q=doc.add_paragraph();q.add_run(title+' ').bold=True;q.add_run(text);return q
def table(headers,rows,widths=None):
 tb=doc.add_table(rows=1,cols=len(headers));tb.autofit=False
 if widths:
  for col,w in zip(tb.columns,widths):col.width=Inches(w)
 for cell,text in zip(tb.rows[0].cells,headers):cell.text=str(text)
 repeat=OxmlElement('w:tblHeader');tb.rows[0]._tr.get_or_add_trPr().append(repeat)
 for row in rows:
  for cell,text in zip(tb.add_row().cells,row):cell.text=str(text)
 for i,row in enumerate(tb.rows):
  for cell in row.cells:
   tcPr=cell._tc.get_or_add_tcPr()
   borders=OxmlElement('w:tcBorders')
   for edge in ('top','left','bottom','right'):
    el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');borders.append(el)
   tcPr.append(borders)
   if i==0:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8E8E8');tcPr.append(shade)
   for para in cell.paragraphs:
    para.paragraph_format.space_after=Pt(4);para.paragraph_format.space_before=Pt(3)
    if i==0:para.paragraph_format.keep_with_next=True
    for run in para.runs:run.font.size=Pt(10.5);run.bold=i==0
 return tb
def link(text,url):
 q=doc.add_paragraph();hy=OxmlElement('w:hyperlink');hy.set(qn('r:id'),q.part.relate_to(url,RT.HYPERLINK,is_external=True))
 r=OxmlElement('w:r');pr=OxmlElement('w:rPr');c=OxmlElement('w:color');c.set(qn('w:val'),'174C71');pr.append(c)
 u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u);r.append(pr);tx=OxmlElement('w:t');tx.text=text;r.append(tx);hy.append(r);q._p.append(hy)
def qa(question,answer):label(question,answer)

h('Dominó: guia de estudo e apresentação',0)
p('Falas para os dez slides, explicações didáticas e perguntas do professor',bold=True)
p('Filipe Bandeira — Introdução à Inteligência Artificial (IMD3001)\nMaterial alinhado à apresentação temática revisada em dezembro de 2026.')
h('Como estudar')
p('Leia primeiro os fundamentos. Depois, estude cada slide em três partes: a fala sugerida, o significado dos conceitos e o exemplo. Ensaie a fala com cronômetro, usando suas próprias palavras. As explicações e perguntas são apoio de estudo; não precisam caber todas nos dez minutos.')
p('O objetivo é conseguir explicar por que a IA toma decisões, o que ela conhece e o que os experimentos permitem concluir. Quando uma pergunta sair do que foi validado, diga qual é o limite e como você investigaria, sem inventar resultados.')
h('Tempo planejado')
table(['Slide','Assunto','Tempo','Acumulado'],[
('1','Abertura','20 s','0:20'),('2','Ambiente e decisões','50 s','1:10'),('3','Arquitetura','50 s','2:00'),('4','Quatro agentes','70 s','3:10'),('5','Hipóteses e histórico','70 s','4:20'),('6','Experimento','60 s','5:20'),('7','Vitórias','80 s','6:40'),('8','Tempo de decisão','50 s','7:30'),('9','Demonstração','80 s','8:50'),('10','Conclusão','70 s','10:00')],[.5,3.5,1,1.5])
p('Base factual: código local, README, relatório final e CSVs em reports/final. A revisão atual tem 144 testes aprovados e comparação de 1.120 partidas. Não há garantia de jogada ótima nem de ausência absoluta de erros.')
link('Repositório do projeto: gusless/domino-project','https://github.com/gusless/domino-project')

page('Fundamentos para entender antes de apresentar')
label('Agente de IA:', 'um programa que percebe uma situação e escolhe uma ação para alcançar um objetivo. Aqui, a ação é uma jogada legal, uma compra ou um passe. Um agente pode usar regras, busca ou simulação; não precisa de rede neural.')
label('Estado:', 'situação do jogo em um momento. O motor guarda mãos, mesa, monte, turno e resultado. A IA deve tomar sua decisão sem consultar o conteúdo real das mãos adversárias.')
label('Ação e sucessor:', 'jogar [2,3] à direita é uma ação; a mesa e a mão resultantes formam o estado sucessor. A mesma peça em pontas diferentes pode produzir consequências diferentes.')
label('Heurística:', 'uma estimativa de quão favorável está uma posição. Serve quando a busca para antes do fim. É uma regra de avaliação, não uma certeza sobre quem vencerá.')
label('Busca e rollout:', 'a busca explora alternativas em uma árvore; um rollout percorre uma sequência de decisões simuladas até terminar, dentro dos limites. Monte Carlo repete rollouts para comparar ações.')
label('Informação oculta:', 'a IA conhece a própria mão e dados públicos. Ela cria situações compatíveis para simular. Dentro de uma simulação, as mãos são hipóteses, não as mãos reais.')
h('PEAS do nosso ambiente')
table(['Elemento','No dominó do projeto'],[
('Desempenho','Vencer esvaziando a mão ou tendo menos pontos no bloqueio; medir também custo de decisão.'),
('Ambiente','Mesa, peças, monte e outros jogadores, em partidas individuais de 2 a 4 participantes.'),
('Atuadores','Escolha de peça e ponta, compra ou passe conforme as regras.'),
('Sensores','Mão própria, mesa, turno, contagens e histórico público.')],[1.3,5.2])
p('Classificação útil: ambiente parcialmente observável, sequencial, discreto e multiagente. As regras de transição são definidas; o sorteio inicial, o monte oculto e políticas aleatórias acrescentam incerteza. Não confundir informação oculta com mudança arbitrária das regras.')
link('Fundamento conceitual: Russell e Norvig, AIMA, busca adversarial','https://aima.cs.berkeley.edu/contents.html')

roteiro=(ROOT/'presentation/ROTEIRO_10_MIN.md').read_text(encoding='utf-8')
scripts=[]
for i in range(1,11):
 block=re.search(rf'## {i} — .*?\n(.*?)(?=\n## |\Z)',roteiro,re.S).group(1)
 quote=re.search('“(.*?)”',block,re.S).group(1)
 scripts.append(re.sub(r'\s+',' ',quote))
scripts[2]=scripts[2].replace('Cada bot recebe uma instância própria do agente: decisões, sorteios e estatísticas não são compartilhados com outro bot.', 'Cada bot recebe uma instância própria. Busca e Monte Carlo mantêm seus próprios sorteios e estatísticas, e os agentes não compartilham mãos ocultas.')
slides=[
('Agentes inteligentes para dominó','20 s; terminar em 0:20',
'Apresente o problema antes dos nomes dos algoritmos. Dominó envolve decisões sob informação incompleta: uma peça pode ser boa agora e abrir uma ponta favorável a um adversário depois. O projeto permite observar e comparar maneiras diferentes de tomar essa decisão.',
'Você tem [2,5] e [2,6], com uma ponta 2. As duas peças encaixam, mas deixam números diferentes na mesa. A IA precisa avaliar qual consequência parece mais favorável.',
'“IA” não significa uma jogada perfeita nem aprendizado por treinamento. Nosso projeto trabalha com estratégias programadas e simulação.',
'Transição: “Antes dos algoritmos, precisamos entender quais regras e informações estão disponíveis.”'),
('Decidir com as outras mãos escondidas','50 s; terminar em 1:10',
'O duplo-seis tem as combinações de zero a seis, sem duplicar a ordem: [2,5] e [5,2] representam a mesma peça. São 28 peças. Com três jogadores, o máximo inicial é 28 // 3 = 9 peças por jogador; nove é o máximo, não o mínimo. O mínimo configurável do projeto é cinco.',
'Quatro jogadores com cinco peças usam 20 peças e deixam oito fora das mãos. Com compra habilitada, elas formam o monte. Com quatro e sete peças, todas as 28 já foram distribuídas e não há compra disponível.',
'Bater é zerar a mão. No bloqueio, vence quem tem menos pontos; empate na menor soma não dá um vencedor único. Compra repetida continua até obter encaixe ou esgotar o monte.',
'Transição: “Essas regras ficam em um motor compartilhado, para os agentes jogarem o mesmo dominó.”'),
('Uma partida, várias estratégias','50 s; terminar em 2:00',
'A interface recebe a escolha humana e desenha a partida. O motor valida a ação e atualiza o estado. O agente escolhe uma ação usando a mesma estrutura de regras. Assim, podemos trocar o algoritmo sem criar outro jogo. Cada bot tem uma instância própria; Busca e Monte Carlo têm geradores e estatísticas próprios. Aleatório e Guloso usam o módulo random para seus sorteios.',
'Com um humano e três bots, cada bot de Busca ou Monte Carlo analisa pela própria perspectiva. P2 não recebe as hipóteses privadas ou as peças reais de P3. Todos podem consultar o mesmo histórico público porque qualquer jogador também poderia observá-lo.',
'Na GUI, o cálculo roda em um trabalhador separado sobre uma cópia da partida. Só a thread principal modifica a interface. Uma identificação de geração impede aplicar resultado de uma rodada anterior.',
'Transição: “Com esse motor comum, comparamos quatro estratégias.”'),
('Quatro maneiras de escolher uma jogada','70 s; terminar em 3:10',
'Aleatório sorteia entre ações legais. Guloso prioriza duplas e depois a maior soma de pontos. Busca antecipa alternativas: dois jogadores usam Minimax com Alfa-Beta; três ou quatro usam Max-n. Monte Carlo avalia ações por partidas simuladas em mãos hipotéticas. Todos devolvem uma ação ao motor.',
'Se [1,1] e [5,6] forem jogáveis, o Guloso do projeto prioriza [1,1] por ser dupla, apesar de [5,6] ter soma maior. Já a Busca pode preferir outra peça conforme as consequências estimadas. Esse exemplo explica a regra, sem afirmar a decisão de uma partida específica.',
'Max-n representa interesses individuais; as três IAs não viram uma equipe. A probabilidade 0,8 do Monte Carlo se refere à escolha gulosa da peça nos rollouts. O lado válido pode ser sorteado. Não é uma chance de vitória.',
'Transição: “Para simular sem enxergar as mãos reais, os agentes precisam construir hipóteses.”'),
('O histórico reduz as possibilidades','70 s; terminar em 4:20',
'A distribuição hipotética atribui as peças desconhecidas às mãos adversárias, ao monte e, quando existem, às peças fora da compra. Mantém quantidades e unicidade. A inferência usa compras e passes para limitar hipóteses, considerando compras e jogadas posteriores. Ela não identifica a peça exata que alguém comprou.',
'As pontas são 2 e 5. O jogador compra porque não tinha encaixe. Antes da compra, faltavam peças com esses números; depois, pode adquirir uma delas. Se comprar três vezes, as pistas precisam considerar cada momento. A identidade das peças compradas permanece oculta.',
'Na Busca, até seis distribuições são geradas por decisão, não por jogo ou por rodada inteira. Monte Carlo usa distribuições em seus rollouts. Os limites podem interromper a análise; uma hipótese inválida não é aceita para continuar.',
'Transição: “Depois de implementar essas decisões, precisamos comparar resultados sob regras controladas.”'),
('Como comparamos os agentes','60 s; terminar em 5:20',
'Seed é um valor inicial para controlar sorteios. O experimento usa 20 seeds e repete distribuições por seed entre as composições, com rotações de lugares. Em dois jogadores são seis combinações de agentes, duas rotações, duas regras de compra e 20 seeds: 480 partidas. Em três: quatro combinações, três rotações, duas regras e 20 seeds: 480. Em quatro: uma combinação, quatro rotações, duas regras e 20 seeds: 160.',
'Somando 480 + 480 + 160 chegamos às 1.120 partidas. “Seis cenários” significa três quantidades de jogadores multiplicadas por duas opções de monte, não seis agentes.',
'O benchmark usa 20 simulações por ação no Monte Carlo; o padrão da aplicação é 50. Portanto, não apresentar o gráfico como se cobrisse todas as configurações possíveis. As rotações não incluem todas as permutações.',
'Transição: “Vamos separar os resultados por cenário, para não tirar uma conclusão a partir de uma média enganosa.”'),
('A compra muda a liderança','80 s; terminar em 6:40',
'Leia primeiro a quantidade de jogadores, depois a cor da regra de monte, depois a estratégia e sua taxa. Cada taxa usa as participações daquele agente, e não o total de 1.120 partidas. Em dois jogadores, cada agente participa de 120 partidas por regra; em três, 180; em quatro, 80.',
'Com dois jogadores e monte, Busca ganhou 74 de 120 participações: 74 ÷ 120 × 100 = 61,7%. Monte Carlo ganhou 68 de 120: 56,7%. Uma diferença descritiva de cinco pontos percentuais nesse cenário não prova vantagem universal.',
'O slide mostra dois e quatro jogadores; os resultados de três estão na fala e no relatório. Nas mesas de dois e três, nem todos os quatro agentes jogam juntos. Por isso, somar suas taxas não produz obrigatoriamente 100%.',
'Transição: “Vencer é uma parte da comparação; também precisamos medir o custo de decidir.”'),
('Tempo médio de decisão','50 s; terminar em 7:30',
'O gráfico usa milissegundos por ação, medidos por fora do agente. Ações incluem jogar, comprar e passar. Uma compra pode custar muito menos que uma decisão com várias alternativas. Por isso, a média não descreve a pior espera que o usuário pode encontrar. O limite de 0,2 segundo é cooperativo, não uma promessa de tempo real estrito.',
'Com quatro jogadores e monte, a Busca teve média de 9,52 ms e o Monte Carlo de 4,08 ms nesta máquina e configuração. Isso informa custo observado; não permite dizer que um algoritmo sempre será duas vezes mais rápido em qualquer computador.',
'Nós de árvore contam estados visitados na Busca. Passos de rollout contam ações simuladas. São unidades diferentes. O experimento não mede consumo de memória ou energia, e esses resultados não devem ser inventados.',
'Transição: “A seguir, mostramos o comportamento do jogo e o que os testes verificaram.”'),
('O jogo em funcionamento','80 s; terminar em 8:50',
'Os 144 testes verificam propriedades do programa: regras, partidas completas, informação oculta, hipóteses, limites, isolamento e controles. Há teste específico que verifica diversidade das mãos e do monte hipotéticos no Monte Carlo, com reprodução pela mesma seed. Testes funcionais não medem sozinhos a força estratégica.',
'Na partida que você jogou, P1 venceu batendo, com zero peças. A tela registrou uma vitória. Isso é compatível com a proposta: humanos podem vencer. Uma única vitória não demonstra que o agente é ruim nem determina sua taxa de vitória geral.',
'No modo humano, mãos e somas de pontos adversárias ficam ocultas até o fim. Na observação IA contra IA, mostrar peças ajuda o público a acompanhar e não muda o que os agentes consultam.',
'Transição: “A implementação funciona dentro desse escopo, mas é importante apresentar seus limites.”'),
('O que aprendemos com o projeto','70 s; terminar em 10:00',
'A entrega combina motor, terminal, Tkinter e quatro estratégias. O resultado acadêmico inclui modelagem, implementação, experimento e interpretação dos limites. A informação oculta é aproximada por distribuições; o horizonte curto pode deixar de enxergar uma consequência distante. Nenhum resultado é uma prova de que sempre escolhemos a melhor jogada.',
'Uma peça pode parecer boa nos próximos três níveis e criar um problema depois. Aumentar a profundidade pode ajudar em certas situações, mas também aumenta o custo. Aumentar hipóteses pode cobrir mais possibilidades, sem garantir uma mão verdadeira ou uma vitória.',
'Evoluções possíveis são mais seeds, outras composições, estudo dos orçamentos e métodos próprios para informação imperfeita. Duplas exigem regras e utilidades de equipe e não estão implementadas nesta versão.',
'Encerramento: “O desempenho depende do cenário. Nosso trabalho permite observar essas diferenças de forma verificável.”'),
]
for i,(title,time,meaning,example,care,transition) in enumerate(slides):
 page(f'Slide {i+1} — {title}')
 p('Tempo: '+time,bold=True)
 h('Fala sugerida')
 p(scripts[i])
 h('Entenda o que está dizendo')
 p(meaning)
 h('Exemplo para explicar')
 p(example)
 h('Ponto de atenção')
 p(care)
 p(transition,bold=True)

page('Minimax, Alfa-Beta e Max-n com exemplos')
h('Minimax: escolher o melhor entre os piores casos')
p('Imagine duas jogadas, A e B. Sob uma hipótese, o adversário pode responder a A produzindo avaliações 3 ou 5 para nossa IA. Ele escolhe a menor, 3. Para B, pode produzir 2 ou 9; escolhe 2. A IA compara 3 e 2 e escolhe A. Esses números são avaliações didáticas, não probabilidades nem dados do benchmark.')
h('Alfa e beta: quando deixar de explorar um ramo')
p('Alfa registra o melhor valor já assegurado ao lado que maximiza. Beta limita o que o lado que minimiza aceita. Se A já assegura 3 e, no ramo B, a primeira resposta adversária dá 2, aquele ramo não pode superar A para o maximizador. Podemos deixar de avaliar o outro filho de B nessa janela. O código corta quando beta ≤ alfa.')
p('A poda preserva a escolha da árvore Minimax naquele modelo e horizonte. Ela não corrige hipóteses incorretas, não expande automaticamente o horizonte e não garante a melhor jogada do dominó real com informação oculta.')
h('Max-n: cada participante escolhe seu componente')
p('Com três jogadores, a avaliação é um vetor (P1, P2, P3). Se P2 pode escolher entre (8, 2, 1) e (3, 7, 0), escolhe a segunda, porque seu componente sobe de 2 para 7. Não escolhe apenas para minimizar P1. No nosso código, a escolha usa scores[actor]. Não se aplica a poda Alfa-Beta comum a esses vetores.')
h('Como o código avalia uma posição ainda não terminal')
p('Para cada jogador, a heurística compara quantidade de peças, pontos restantes e mobilidade com os adversários. Uma comparação é: 20 × (peças do outro − minhas peças) + pontos do outro − meus pontos + 2 × (minha mobilidade − mobilidade do outro). A avaliação considera o menor valor dessas comparações. Mobilidade é a quantidade de índices de peças jogáveis, não o total de lados possíveis.')
p('Vitória terminal recebe +10.000, derrota −10.000 e empate 0. Os pesos 20 e 2 são escolhas heurísticas do código, não valores aprendidos nem parâmetros comprovadamente ótimos. Fonte: _evaluate, _evaluate_vector, _search e _search_maxn em agents/minimax_agent.py.')
link('Max-n e limites da poda multijogador: Sturtevant e Korf (2000)','https://www.aaai.org/Papers/AAAI/2000/AAAI00-031.pdf')

page('Monte Carlo: da hipótese à escolha')
p('PIMC significa Perfect Information Monte Carlo. O agente cria uma distribuição hipotética das peças ocultas e simula como se essa distribuição estivesse definida. Depois agrega resultados de várias simulações. A informação completa pertence à hipótese, não ao jogo real.')
for title,body in [
('1. Ações candidatas.','Enumera peça e ponta legais. Uma mesma peça pode originar duas candidatas quando cabe nos dois lados.'),
('2. Distribuição.','Embaralha as peças desconhecidas e tenta repartir mãos e monte respeitando as restrições públicas. A recuperação limitada não é garantia de amostragem uniforme da distribuição posterior.'),
('3. Rollout.','Aplica uma candidata e continua a partida simulada. Quando há mais de uma peça jogável, usa a escolha gulosa com probabilidade 0,8; no restante, sorteia. Entre lados válidos, pode sortear.'),
('4. Resultado.','Vitória simulada vale 1, empate 0,5 e derrota 0. Em igualdade da média, a diferença de pontos simulados ajuda a desempatar as ações.'),
('5. Lote completo.','Cada lote avalia todas as candidatas. Um lote interrompido não entra na comparação, para não beneficiar a ação que apareceu primeiro.'),
('6. Reserva legal.','Sem lote completo, devolve uma peça legal de reserva, priorizando dupla e soma. Uma ação forçada dispensa rollouts e não recebe taxa de vitória inventada.')]:label(title,body)
h('Exemplo numérico')
p('Em um exemplo didático com dez simulações completas por candidata, A obtém seis vitórias e dois empates: (6 + 2 × 0,5) ÷ 10 = 0,7. B obtém cinco vitórias e dois empates: 0,6. A é preferida. Esse score é uma avaliação amostral, não uma probabilidade calibrada de vencer a partida real.')
h('Orçamentos e diferença em relação à Busca')
p('A aplicação usa até 50 simulações por candidata; o benchmark final usa 20. Tempo padrão: 0,2 s, com limite de 200 ações por rollout. Se houver quatro candidatas e o orçamento permitir, 20 lotes podem concluir 80 rollouts. “Até seis hipóteses” é o parâmetro da Busca, não o parâmetro do Monte Carlo.')
p('Fonte: agents/monte_carlo_agent.py, agents/sampling.py e MONTE_CARLO.md. Não se trata de MCTS/UCT: esta implementação não mantém uma árvore com seleção por UCT e retropropagação de visitas.')

page('Resultados completos para consultar')
report=json.loads((ROOT/'reports/final/benchmark_summary.json').read_text(encoding='utf-8'))
def fmt(v,d=1):return str(Decimal(str(v)).quantize(Decimal('1.'+'0'*d),rounding=ROUND_HALF_UP)).replace('.',',')
h('Taxa de vitória por participação (%)')
rows=[]
for n in (2,3,4):
 for stock in (False,True):
  r=[x for x in report['rows'] if x['players']==n and x['stock']==stock]
  rows.append([n,'Sim' if stock else 'Não',r[0]['participations']]+[fmt(x['win_rate_pct']) for x in r])
table(['Jog.','Monte','N/agente','Aleatório','Guloso','Busca','M. Carlo'],rows,[.6,.6,.8,1.15,.95,.95,1.45])
p('A liderança descritiva depende do cenário. Resultados com quantidades de jogadores diferentes não têm a mesma referência: em uma mesa de quatro, só há um vencedor entre quatro participantes, enquanto em uma mesa de dois há um entre dois.')
h('Tempo médio por ação com monte (ms)')
rows=[]
for n in (2,3,4):
 rows.append([n]+[fmt(next(x for x in report['rows'] if x['players']==n and x['stock'] and x['agent']==name)['mean_ms'],2) for name in ('Busca','Monte Carlo')])
table(['Jogadores','Busca','Monte Carlo'],rows,[2,2,2.5])
h('O que os intervalos significam')
p('O score experimental é 1 por vitória, 0,5 por empate e 0 por derrota. Os intervalos exploratórios de 95% usam 2.000 reamostragens em blocos de seed. Partidas da mesma seed podem estar relacionadas; tratá-las como independentes exageraria a precisão. Esses intervalos não são os da taxa de vitória e não formam, sozinhos, um teste de diferença entre dois agentes.')
h('O que foi efetivamente medido')
p('Foram 20.381 ações: 14.448 jogadas, 4.487 compras e 1.446 passes. Há 20 seeds, cinco peças por jogador e agentes distintos por mesa. O JSON guarda também mediana, P95, máximo e métricas internas. P95 é um percentil de latência observado, não um limite garantido.')
p('Fonte: reports/final/benchmark_summary.json, games.csv e decisions.csv. Tempos podem variar com máquina, carga e interrupções pelo orçamento. Dados anteriores à última correção não devem ser misturados a estas tabelas.')

faqs=[
('Perguntas do professor — algoritmos',[
('Por que isso é IA se não há rede neural?','IA também inclui busca, heurísticas e decisão sob incerteza. O agente percebe o estado disponível e escolhe uma ação para buscar a vitória. Não foi treinada uma rede neural neste projeto.'),
('É Minimax puro?','O núcleo para dois jogadores usa Minimax com Alfa-Beta, mas a informação oculta é aproximada por hipóteses e há limites de profundidade e custo. Portanto, não resolvemos exatamente o jogo completo de informação imperfeita.'),
('Por que Max-n para três ou quatro?','Cada participante individual quer melhorar o próprio resultado. Max-n usa um componente de utilidade por jogador e escolhe pelo componente do ator da vez. É mais alinhado a esse objetivo que supor uma coalizão adversária.'),
('Por que não manter paranoid?','Paranoid considera os adversários minimizando nossa utilidade, como uma coalizão na busca. É uma aproximação possível, mas não representa perfeitamente jogadores individuais. A referência histórica continua interna; o modo automático usa Max-n para 3/4.'),
('Alfa-Beta deixa a IA mais inteligente?','Ela economiza exploração de ramos sem alterar a escolha Minimax no mesmo modelo e horizonte. Essa economia pode permitir mais busca, mas não garante vencer nem melhora sozinha a qualidade das hipóteses.'),
('Qual é a complexidade da Busca?','Sem poda, uma árvore com fator de ramificação b e profundidade d cresce aproximadamente como O(b^d), multiplicado pelas hipóteses. A poda depende da ordem e do estado; Max-n aqui não recebe a poda Alfa-Beta comum. Não medimos um ganho assintótico no benchmark.'),
('O Monte Carlo é MCTS?','Não. Ele compara ações por rollouts em distribuições hipotéticas, em uma forma de PIMC. Não implementa seleção UCT, expansão e retropropagação em uma árvore persistente.'),
('Por que limitar a profundidade a três?','Foi a configuração escolhida para manter custo viável. Ela é uma escolha de engenharia, não uma prova de ótimo. Cada ação simulada reduz o horizonte; compras e passes também contam como ações na busca.')]),
('Perguntas do professor — informação e regras',[
('A IA está olhando a minha mão?','Não para decidir. Ela consulta sua própria mão, mesa, contagens e histórico. Há testes com estruturas sentinelas que falham se o agente tentar iterar ou indexar as peças ocultas reais.'),
('Como deduz que faltou um número?','Comprar ou passar só é permitido quando não há encaixe. As pontas naquele momento dão uma restrição necessária sobre a mão anterior. Compras e jogadas posteriores alteram o que ainda podemos concluir.'),
('Ela sabe qual peça eu comprei?','Não. A compra é pública, mas sua identidade continua oculta. A hipótese pode atribuir peças possíveis, sem consultar o resultado real da compra.'),
('Quantas hipóteses são geradas?','Busca usa até seis distribuições por decisão; pode concluir menos por orçamento. Monte Carlo tenta até 20 ou 50 lotes por decisão, conforme a configuração; cada lote avalia todas as candidatas com uma simulação por candidata. Não são seis no jogo inteiro.'),
('Por que seis especificamente?','É um compromisso configurável entre cobertura e custo. Não há propriedade matemática que faça seis ser o número ideal. Para justificar outro valor, seria necessário comparar configurações com o mesmo método.'),
('E se não conseguir uma hipótese válida?','A amostragem e a recuperação têm limites. O agente interrompe a análise e mantém uma ação legal de reserva. Não usa as mãos reais nem aceita uma distribuição que viole restrições para conseguir continuar.'),
('Três IAs se ajudam contra um humano?','Não há equipe nesta versão. Cada instância decide pela sua perspectiva e busca a própria vitória. O histórico é público, mas hipóteses e mãos ocultas não são compartilhadas como estratégia de cooperação.'),
('Por que não há duplas?','O escopo atual é individual de 2 a 4. Duplas exigem objetivo de equipe, identificação do parceiro e validações próprias. Não basta colocar quatro jogadores; quatro individuais não equivalem a duas duplas.')]),
('Perguntas do professor — testes e resultados',[
('Qual agente é o melhor?','Não demonstramos um vencedor universal. Monte Carlo e Busca lideraram cenários diferentes. É preciso informar jogadores, regra de monte e parâmetros antes de comparar.'),
('Ganhei da IA. Isso mostra um defeito?','Não por si só. A IA é limitada e enfrenta incerteza, e humanos podem jogar melhor em uma partida. Um defeito seria violar regras, ler peças ocultas ou não executar a decisão corretamente. Força estratégica precisa de muitas partidas.'),
('80% quer dizer que Monte Carlo vence 80%?','Não. É a probabilidade de escolher uma peça pela regra gulosa nos rollouts quando há alternativas. A taxa de vitória real é outra medida, obtida nas partidas de comparação.'),
('1.120 partidas provam superioridade?','Não. Há 20 seeds, partidas relacionadas, várias regras e configurações limitadas. São evidências exploratórias. Precisaríamos ampliar os experimentos e fazer uma comparação estatística apropriada para uma afirmação mais forte.'),
('Por que a taxa não soma 100% entre agentes?','Nem todos os agentes participam juntos nas mesas de dois e três. Cada taxa usa seu próprio conjunto de participações. Empates também não contam como vitória.'),
('Como o experimento tentou ser justo?','Mesmo motor, cinco peças, regras explícitas, distribuição controlada por seed e rotações cíclicas de lugares. Ainda há limites: não testamos todas as permutações, agentes repetidos ou todos os orçamentos possíveis.'),
('Os 144 testes provam que a IA joga bem?','Eles verificam propriedades funcionais e regressões; não provam a melhor decisão. A comparação de partidas avalia desempenho observado. Testes e benchmark respondem a perguntas diferentes.'),
('Mais simulações sempre melhoram?','Podem reduzir parte da variação da amostragem, mas aumentam custo e não corrigem automaticamente viés da modelagem. Com limite de tempo, mais simulações configuradas nem sempre são concluídas. Não prometemos melhora monotônica.')]),
]
for title,items in faqs:
 page(title)
 for question,answer in items:qa(question,answer)

page('Demonstração e preparação para o dia')
h('Antes de apresentar')
for text in ['Abra a apresentação e deixe o jogo preparado antes de começar o cronômetro.','Ensaie uma vez entendendo os conceitos e outra respeitando os dez minutos.','Combine quem apresenta cada parte. Uma divisão possível é slides 1–3, 4–6 e 7–10, ajustando à participação do grupo.','Tenha os gráficos e o guia disponíveis para consulta; não leia o Word durante toda a exposição.']:
 p(text,style='List Bullet')
h('Como abrir o jogo')
p('No PowerShell, acesse C:\\Projetos\\domino-project e execute .\\.venv\\Scripts\\python.exe main.py. Escolha 1 para a interface gráfica.')
p('Configure quatro jogadores, cinco peças, compra habilitada e compra apenas uma desmarcada. No modo humano, P1 é você. Para exibir decisões sem intervenção humana, selecione IA contra IA. O programa permite estratégias por assento na interface.')
h('Demonstração em até quarenta segundos')
for text in ['Mostre que as mãos adversárias ficam ocultas no modo humano.','Execute uma jogada legal ou mostre uma compra quando não houver encaixe.','Na observação, mostre Pausar e Passo: um clique executa uma ação e permanece pausado.','Aponte o painel de tempo e estratégia. Se faltar tempo, use a captura do slide e siga para a conclusão.']:
 p(text,style='List Number')
h('Se o professor pedir para abrir o código')
table(['Onde procurar','O que explicar'],[
('domino/game.py e rules.py','Validação, compra, bloqueio e resultado.'),('agents/minimax_agent.py','Observação, hipóteses, heurística, Minimax e Max-n.'),('agents/monte_carlo_agent.py','Lotes, rollout, limites e score.'),('agents/sampling.py','Distribuição conjunta e recuperação restrita.'),('interfaces/gui.py','Instâncias por bot, privacidade e trabalhador.'),('tools/final_benchmark.py','Seeds, lugares, configurações e registros.')],[2.7,3.8])

page('Revisão rápida e fontes para aprofundar')
h('Frases seguras para a apresentação')
for text in ['“Conhece a própria mão e dados públicos; simula mãos possíveis.”','“Minimax e Alfa-Beta para dois, Max-n para três ou quatro individuais.”','“As seis hipóteses são por decisão da Busca.”','“Oitenta por cento é a política gulosa do rollout, não a taxa de vitória.”','“Os resultados dependem do cenário e dos parâmetros.”','“Testes funcionais e força estratégica são validações diferentes.”']:
 p(text,style='List Bullet')
h('Evite estas afirmações')
p('Evite dizer que a IA sabe a mão adversária, aprende por treinamento a cada partida, é invencível, usa Alfa-Beta comum no Max-n ou já possui modo duplas. Não afirme que os tempos médios são máximos garantidos ou que a rubrica do professor foi validada integralmente: ela não foi fornecida.')
h('Teste sua compreensão sem consultar')
p('Explique por que comprar com pontas 2 e 5 não impede ter esses números depois. Dê um exemplo de Minimax. Diga quem escolhe cada componente no Max-n. Diferencie rollout de hipótese. Calcule 74 vitórias em 120 participações. Explique por que sua vitória humana não invalida o agente.')
h('Fontes do projeto')
p('README.md, MINIMAX.md, MONTE_CARLO.md, reports/final/ANALISE.md e benchmark_summary.json. Os CSVs permitem conferir as partidas e decisões. O código é a referência para o comportamento implementado; os exemplos numéricos didáticos deste guia não são novos experimentos.')
p('As referências conceituais estão nos links ao longo do guia: AIMA, de Russell e Norvig, e o artigo de Sturtevant e Korf sobre busca multijogador. Não afirmar que Max-n foi ensinado ou exigido pelo professor sem confirmar com o material da disciplina.')
h('Como responder quando não souber')
p('“Esse ponto não foi medido nesta comparação. O que validamos foi X. Para responder com segurança, eu faria Y.” Por exemplo: não medimos memória; para compará-la, precisaríamos registrar uso de memória sob a mesma configuração. Essa resposta é mais correta que inventar um número.')

doc.save(OUT)
print(OUT)
print('Paragrafos:',len(doc.paragraphs),'Tabelas:',len(doc.tables))
