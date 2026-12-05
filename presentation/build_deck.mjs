// Conteúdo editável do material de revisão. Executar na apresentação conectada.
import { makeSpeakerNotesParagraphs } from 'file:///C:/Users/07662579409/.codex/plugins/cache/openai-primary-runtime/presentations/26.1204.11421/skills/presentations/container_tools/artifact_tool_utils.mjs';

const C={bg:'#F5F7F4',ink:'#102A2A',green:'#087F72',muted:'#526462',gold:'#C58622'};
function text(s,str,x,y,w,h,size=24,bold=false,color=C.ink){
 const t=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
 t.text=str;t.text.style={fontFamily:'Arial',fontSize:`${size}pt`,bold,color};return t;
}
function base(p,title,sub,source){
 const s=p.slides.add({width:1280,height:720});s.background.fill=C.bg;
 text(s,title,64,38,1150,78,32,true);text(s,sub,64,120,1150,55,18,false,C.muted);
 text(s,source,64,666,1150,33,10,false,C.muted);return s;
}
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});}
function column(s,x,title,body){text(s,title,x,215,350,65,25,true,C.green);text(s,body,x,295,345,290,22);}
function chart(s,position,categories,series,max){return s.charts.add('bar',{
 position,categories,series,hasLegend:true,legend:{position:'bottom'},
 barOptions:{direction:'column',grouping:'clustered'},
 dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:'13pt'}},
 xAxis:{textStyle:{fontSize:'15pt'}},yAxis:{min:0,max,textStyle:{fontSize:'13pt'},majorGridlines:{style:'solid',fill:'#D6DFD9',width:1}},
 chartFill:C.bg,plotAreaFill:C.bg
});}

export function build(p,data,section){
 if(section===1){
  let s=base(p,'O desafio é decidir sem ver as outras mãos','Domínio: dominó duplo-seis, 28 peças, partidas individuais','Fonte: regras implementadas pelo grupo e histórico público da partida.');
  column(s,64,'Ambiente','2 a 4 jogadores\n5 até 28 ÷ jogadores¹\nCom ou sem monte\nSem duplas nesta versão');
  column(s,467,'Percepção e ação','Própria mão e mesa\nContagens e histórico\nJogar peça e escolher ponta\nComprar ou passar');
  column(s,870,'Objetivo','Esvaziar a mão\nNo bloqueio: menos pontos\nVitória individual\nEmpate quando previsto');
  text(s,'¹ Quantidade máxima inteira. Sem encaixe: comprar até encaixar ou esgotar o monte.',64,604,1150,44,17,false,C.muted);
  notes(s,['50 s. Apresentar o problema como ambiente parcialmente observável, sequencial e multiagente. A medida de desempenho é vencer; ações precisam respeitar o motor.','Explicar que quatro jogadores com sete peças consomem as 28 peças: marcar compra não cria peças extras. Cinco peças deixam um monte real.'],['domino/game.py, domino/rules.py e README.md.']);
  s=base(p,'Um motor atende à interface e aos agentes','A estratégia escolhe uma ação; o motor valida e atualiza a partida','Fonte: arquitetura do projeto e validação local da interface.');
  column(s,64,'Interface','Tkinter ou terminal\nConfiguração e jogadas\nObservação de IA × IA\nPainel de métricas');
  column(s,467,'Motor','Estado e regras\nAções legais\nHistórico público\nFim e placar da rodada');
  column(s,870,'Agentes','Um objeto por bot\nDecisão independente\nBusca fora da thread Tk\nResultado aplicado na GUI');
  text(s,'Fluxo: interface → decisão → ação validada pelo motor → atualização da tela',64,598,1150,48,22,true,C.green);
  notes(s,['50 s. Mostrar a separação de responsabilidades: trocar estratégia não exige reescrever o dominó.','Na GUI, um trabalhador calcula sobre uma cópia. A thread principal recebe o resultado; resultados antigos são descartados. Cada bot usa sua própria perspectiva, sem formar equipes.'],['interfaces/gui.py; interfaces/cli.py; agents/base.py; domino/actions.py; tests/test_delivery.py.']);
  s=base(p,'Quatro estratégias permitem comparar decisões','Busca e simulação acrescentam antecipação às referências simples','Fonte: implementações do grupo; Russell e Norvig; Sturtevant e Korf (2000).');
  const rows=[['Aleatório','Sorteia peça e lado válidos. Referência de baixo custo.'],['Guloso','Prioriza duplas e depois maior soma de pontos.'],['Busca','2: Minimax + Alfa-Beta; 3/4: Maxⁿ, cada um busca seu resultado.'],['Monte Carlo','PIMC: mãos hipotéticas e partidas simuladas semigulosas.']];
  rows.forEach((r,i)=>{text(s,r[0],64,205+i*91,265,64,25,true,C.green);text(s,r[1],340,205+i*91,875,72,22);});
  text(s,'Busca limitada e simulação são aproximações. Nenhum agente foi treinado offline.',64,595,1150,50,20,false,C.muted);
  notes(s,['70 s. Minimax maximiza nossa avaliação e minimiza a do adversário. Alfa-Beta evita ramos que não mudariam a escolha naquele modelo.','Max-n devolve um vetor de utilidades: o jogador da vez escolhe o melhor componente para si. Não usamos Alfa-Beta comum no Max-n.','Monte Carlo avalia ações por rollouts. A chance de 80% é da política gulosa dentro das simulações, não da vitória. A avaliação atribui meio ponto a empate simulado, sem alterar a pontuação real.'],['agents/random_agent.py; agents/greedy_agent.py; agents/minimax_agent.py; agents/monte_carlo_agent.py.','Russell e Norvig, Artificial Intelligence: A Modern Approach, capítulo de busca adversarial: https://aima.cs.berkeley.edu/contents.html','Sturtevant e Korf, On Pruning Techniques for Multi-Player Games (2000): https://www.aaai.org/Papers/AAAI/2000/AAAI00-031.pdf']);
  s=base(p,'O histórico restringe hipóteses; não revela mãos','Exemplo: pontas 2 e 5, adversário sem encaixe vai ao monte','Fonte: inferência implementada e testes de informação oculta.');
  column(s,64,'Antes da compra','Não tinha peça com 2 ou 5\nA ausência é uma pista\nNão sabemos suas peças\nUma compra é pública');
  column(s,467,'Depois da compra','Pode adquirir 2 ou 5\nA identidade fica oculta\nJogadas atualizam limites\nHipóteses são revisadas');
  column(s,870,'Na decisão da IA','Busca: até 6 distribuições\nMonte Carlo: por simulação\nMãos + monte hipotéticos\nReserva legal se faltar tempo');
  text(s,'A amostragem é conjunta e limitada. Hipóteses incompatíveis não viram fallback.',64,597,1150,48,21,true,C.green);
  notes(s,['70 s. As seis distribuições são por decisão da Busca, não por jogo inteiro. O Monte Carlo tem outro orçamento, por ação candidata.','As distribuições preservam peças únicas e tamanhos das mãos. O conteúdo real das mãos dos adversários e a ordem do monte não entram na decisão.','As pistas não permitem descobrir exatamente a mão. Se o orçamento acabar, a IA ainda devolve uma jogada legal.'],['agents/sampling.py; MinimaxAgent._compute_hand_constraints; MonteCarloAgent._compute_hand_constraints; tests/test_delivery.py.']);
 }
 if(section===2){
  let s=base(p,'A comparação cobre seis cenários de regras','20 seeds • 2, 3 e 4 jogadores • com e sem monte • 5 peças iniciais','Fonte: experimento final de 05/12/2026, Windows, Python 3.13.17.');
  text(s,'1.120',64,218,450,110,70,true,C.green);text(s,'partidas completas',64,335,450,60,27);
  text(s,'20.381 ações registradas',64,425,450,75,27,true);
  text(s,'Lugares balanceados por rotações cíclicas\nMesmas distribuições por seed\nAgentes distintos em cada mesa\nTempo medido por ação, incluindo compra/passe',550,218,660,240,23);
  text(s,'Busca: profundidade 3, até 6 hipóteses, 2.500 nós, 0,2 s\nMonte Carlo: até 20 simulações por ação, política gulosa 0,8, 0,2 s',550,493,660,100,19,false,C.muted);
  notes(s,['60 s. Explicar o controle de lugares e a reutilização das distribuições. São 480 partidas de dois, 480 de três e 160 de quatro jogadores.','Este benchmark usa 20 simulações no Monte Carlo; a aplicação usa 50 por padrão. Não é comparação de todos os ajustes possíveis nem cobertura de todas as permutações ou agentes repetidos.','Tempos e decisões podem variar quando o limite temporal interfere. Seeds tornam os sorteios controlados, não garantem idêntica execução sob qualquer máquina.'],['tools/final_benchmark.py; reports/final/benchmark_summary.json; games.csv; decisions.csv.']);
  s=base(p,'A regra de compra muda a liderança observada','Taxa de vitória (%) • os quatro agentes • 20 seeds por cenário','Fonte: comparação final do grupo. Taxas usam participações de cada estratégia; empates não são vitórias.');
  for(const [n,x] of [[2,64],[4,670]]){
   text(s,`${n} jogadores`,x,185,545,42,24,true);
   chart(s,{left:x,top:232,width:545,height:330},['Aleatório','Guloso','Busca','Monte Carlo'],[false,true].map((stock,i)=>({name:stock?'Com monte':'Sem monte',values:data.rows.filter(r=>r.players===n&&r.stock===stock).map(r=>+r.win_rate_pct.toFixed(1)),fill:i?C.gold:C.green})),80);
  }
  text(s,'Não há vencedor universal. Diferenças pequenas exigem cautela.',64,600,1150,46,25,true,C.green);
  notes(s,['80 s. Em dois jogadores sem monte, Monte Carlo vence 61,7%; com monte, Busca vence 61,7% (Monte Carlo: 56,7%). Compare dentro de cada cenário, não entre quantidades de jogadores.','Em quatro jogadores, Monte Carlo lidera sem monte (30%) e Busca com monte (32,5%). As amostras são pequenas: 80 participações por agente em cada cenário de quatro.','Três jogadores: Monte Carlo lidera sem monte (36,7%) e com monte (43,3%). Gráficos completos e intervalos exploratórios de score estão no relatório.','Não anunciar superioridade estatística: 20 seeds, partidas correlacionadas e vários cenários. As estratégias de dois/três nem sempre participam da mesma partida, portanto taxas entre agentes não somam necessariamente 100%.'],['reports/final/benchmark_summary.json, rows por players e stock; reports/final/ANALISE.md.']);
  s=base(p,'Monte Carlo teve menor tempo médio por ação','Tempo médio por ação (ms) • cenários com monte • menor é mais rápido','Fonte: medição externa por ação, experimento final. Nós de árvore e passos de rollout não são equivalentes.');
  chart(s,{left:64,top:205,width:760,height:390},['2 jogadores','3 jogadores','4 jogadores'],['Busca','Monte Carlo'].map((agent,i)=>({name:agent,values:data.rows.filter(r=>r.stock&&r.agent===agent).map(r=>+r.mean_ms.toFixed(2)),fill:i?C.gold:C.green})),12);
  text(s,'Aleatório e Guloso\nMédia < 0,01 ms\n\nMais rapidez não prova\nmelhor decisão.',875,245,335,250,24,true);
  text(s,'A comparação de tempos depende da máquina, do orçamento e das regras.',64,604,1150,45,20,false,C.muted);
  notes(s,['50 s. Mostrar os tempos com compra: Busca 6,41 / 7,66 / 9,52 ms e Monte Carlo 2,62 / 3,60 / 4,08 ms para dois/três/quatro.','Monte Carlo com 20 simulações foi mais rápido em média nos seis cenários. O padrão de 50 da GUI pode levar mais tempo. As médias incluem ações simples de compra e passe; não equivalem à latência máxima de uma jogada.','O JSON registra também P95 e máximo. Não comparar a coluna de nós da Busca com ações dos rollouts como se fossem a mesma unidade.'],['reports/final/benchmark_summary.json, mean_ms; tools/final_benchmark.py; charts/mean_ms.svg.']);
 }
 if(section===3){
  let s=base(p,'A interface torna as decisões observáveis','Modo humano preserva mãos ocultas; observação permite acompanhar os bots','Fonte: captura local da interface revisada; suíte automatizada e verificação visual.');
  s.images.add({path:'C:/Projetos/domino-project/presentation/gui_validada.png',alt:'Partida de um humano contra três IAs, com mãos adversárias ocultas.',fit:'contain',position:{left:64,top:196,width:820,height:460}});
  text(s,'144 testes aprovados\n\nPausa e passo único\nPartidas completas\nBots independentes\nHipóteses válidas\nMãos ocultas',915,218,300,360,23,true,C.green);
  notes(s,['80 s, incluindo demonstração curta. Abrir main.py, interface gráfica, quatro jogadores e cinco peças, compra habilitada e modo humano.','Mostrar mãos ocultas e uma jogada legal. Em observação IA vs IA, usar Pausar e Passo: uma ação por clique. Não tentar concluir uma partida inteira durante a apresentação.','Se a demonstração ao vivo consumir mais de 40 s, usar esta captura e seguir. A suíte valida privacidade, regras, isolamento e controles; não é garantia de ausência de qualquer falha.'],['presentation/gui_validada.png: captura de 05/12/2026.','pytest -q -p no:cacheprovider tests: 144 aprovados; tests/test_delivery.py e demais regressões.']);
  s=base(p,'Agentes jogáveis e resultados comparáveis','Busca e simulação funcionam com informação oculta e custo controlado','Fontes: código e experimento do grupo; AIMA; Sturtevant e Korf (2000).');
  column(s,64,'Entregue','Motor + terminal + GUI\nQuatro estratégias\nInferência pelo histórico\nExperimento e gráficos');
  column(s,467,'Limites','Hipóteses são aproximações\nHorizonte e tempo limitados\nSem melhor jogada garantida\nSem duplas ou treinamento');
  column(s,870,'Conclusão','A regra muda o resultado\nCusto e força são distintos\nComparar por cenário\nExpandir seeds no futuro');
  text(s,'O desempenho depende das regras e da informação disponível.',64,599,1150,52,23,true,C.green);
  notes(s,['70 s. Retomar a pergunta: conseguimos construir agentes independentes que jogam sem consultar mãos reais adversárias, usando regras e hipóteses verificáveis.','O experimento não elege um campeão absoluto. A comparação e os limites são parte do resultado acadêmico.','Evoluções: mais seeds e composições de mesa, estudo de orçamentos, métodos específicos para informação imperfeita e, em escopo separado, duplas. Não prometer que isso já está implementado.','Fechar aos 10 minutos. Materiais e correções estão preparados para revisão do grupo; a aderência à rubrica detalhada e o uso de Max-n devem ser confirmados pelo grupo/professor.'],['README.md; reports/final/ANALISE.md; MINIMAX.md; MONTE_CARLO.md.','Russell e Norvig: https://aima.cs.berkeley.edu/contents.html','Sturtevant e Korf: https://www.aaai.org/Papers/AAAI/2000/AAAI00-031.pdf']);
 }
}
