// Identidade visual da apresentação. Conteúdo e gráficos permanecem editáveis.
import { makeSpeakerNotesParagraphs } from 'file:///C:/Users/07662579409/.codex/plugins/cache/openai-primary-runtime/presentations/26.1204.11421/skills/presentations/container_tools/artifact_tool_utils.mjs';

const P={green:'#123E32',deep:'#09291F',cream:'#F5F0E3',ink:'#172E27',gold:'#BE9148',muted:'#587065',pale:'#D4DED4',white:'#FFFCF5'};
const none={style:'solid',fill:'none',width:0};
function box(s,x,y,w,h,fill,line='none',radius=0){return s.shapes.add({name:'Elemento visual',geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:line==='none'?none:{style:'solid',fill:line,width:1},borderRadius:radius});}
function t(s,str,x,y,w,h,size=22,bold=false,color=P.ink,name='Texto'){
 const q=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:none});q.text=str;q.text.insets=0;q.text.style={fontFamily:'Arial',fontSize:`${size}pt`,color,bold};return q;
}
const dots={0:[],1:[[.5,.5]],2:[[.27,.27],[.73,.73]],3:[[.27,.27],[.5,.5],[.73,.73]],4:[[.27,.27],[.73,.27],[.27,.73],[.73,.73]],5:[[.27,.27],[.73,.27],[.5,.5],[.27,.73],[.73,.73]],6:[[.27,.24],[.73,.24],[.27,.5],[.73,.5],[.27,.76],[.73,.76]]};
for(let n=0;n<=6;n++)if(dots[n].length!==n)throw new Error('Quantidade de pontos inválida');
function domino(s,x,y,h,a,b,back=false){
 const w=h*2;box(s,x+3,y+5,w,h,'#000000/12','none',h*.1);box(s,x,y,w,h,back?P.green:P.white,back?P.gold:'#D8D1BF',h*.08);
 if(back){box(s,x+8,y+8,w-16,h-16,P.green,P.gold,h*.04);return;}
 box(s,x+h-.5,y+h*.13,1,h*.74,'#B8B5A8');
 for(const [num,offset] of [[a,0],[b,h]])for(const [dx,dy] of dots[num]){
  const d=h*.105;s.shapes.add({name:'Ponto de dominó',geometry:'ellipse',position:{left:x+offset+dx*h-d/2,top:y+dy*h-d/2,width:d,height:d},fill:P.ink,line:none});
 }
}
function page(p,index,title,subtitle,dark=false){
 const s=p.slides.add({width:1280,height:720});s.background.fill=dark?P.green:P.cream;
 t(s,title,64,52,1060,65,32,true,dark?P.cream:P.ink,'Title');
 t(s,subtitle,64,126,1120,55,18,false,dark?P.pale:P.muted,'Subtitle');
 domino(s,1138,52,33,Math.floor(index/6),index%6);
 return s;
}
function footer(s,text,dark=false){t(s,text,64,672,1150,26,10,false,dark?'#B7CBBF':P.muted,'Fonte');}
function cues(s,source){const parts=source.notes.split('\n\n\nSources\n');const lines=parts[0].replace(/^Notes\n/,'').split('\n').filter(Boolean);s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:lines,sources:(parts[1]||'').split('\n').filter(Boolean)});}
function chart(s,x,y,w,h,categories,series,max,dark=false){
 return s.charts.add('bar',{position:{left:x,top:y,width:w,height:h},categories,series,hasLegend:true,
 legend:{position:'bottom',textStyle:{fontSize:'13pt',fill:dark?P.cream:P.ink}},
 barOptions:{direction:'column',grouping:'clustered',gapWidth:120},
 chartFill:dark?P.green:P.cream,plotAreaFill:dark?P.green:P.cream,
 dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:'14pt',fill:dark?P.cream:P.ink}},
 xAxis:{textStyle:{fontSize:'15pt',fill:dark?P.cream:P.ink}},
 yAxis:{min:0,max,textStyle:{fontSize:'13pt',fill:dark?P.pale:P.muted},majorGridlines:{style:'solid',fill:dark?'#446457':'#D8DBCD',width:1}}
 });
}

export function createCover(p,notes){
 const s=p.slides.add({width:1280,height:720});s.background.fill=P.deep;
 s.images.add({path:'C:/Projetos/domino-project/presentation/capa_domino_corrigida.png',alt:'Ilustração de dominós sobre mesa verde, com a peça superior direita corrigida',fit:'cover',position:{left:0,top:0,width:1280,height:720}});
 t(s,'Introdução à Inteligência Artificial',64,100,600,40,18,false,P.cream);
 t(s,'Agentes inteligentes\npara dominó',64,213,590,184,42,true,P.cream,'Title');
 t(s,'Decisões com informação oculta\ne comparação experimental',64,428,560,85,23,false,P.pale,'Subtitle');
 t(s,'Augusto César\nBernardo Aquino Tavares\nFilipe Bandeira',64,568,800,82,16,false,P.cream);
 const date=t(s,'Dezembro de 2026',1000,671,220,28,12,false,P.pale);date.text.italic=true;
 cues(s,{notes:notes[0].notes+'\nCapa: ilustração editorial. A peça superior direita foi corrigida para dois pontos acima e cinco abaixo, mantendo a composição visual anterior.'});return s;
}

export function drawCoverArtwork(s){
 box(s,668,0,612,720,'#103A2E');
 box(s,668,0,4,720,P.gold);
 // Uma única cadeia, com 6–6 e 3–3 nos contatos e sem peças repetidas.
 const chain=[[6,6],[6,3],[3,5]];
 validateChain(chain);
 chain.forEach(([a,b],i)=>domino(s,697+i*170,280,84,a,b));
 // Mãos ocultas ilustrativas, separadas da cadeia.
 domino(s,774,447,54,0,0,true);
 domino(s,896,447,54,0,0,true);
 domino(s,1018,447,54,0,0,true);
}

export function validateChain(chain){
 const seen=new Set();
 for(let i=0;i<chain.length;i++){
  const [a,b]=chain[i];
  if(!Number.isInteger(a)||!Number.isInteger(b)||a<0||b<0||a>6||b>6)throw new Error('Peça inválida');
  const key=[a,b].sort((x,y)=>x-y).join(',');
  if(seen.has(key))throw new Error('Peça repetida na cadeia');seen.add(key);
  if(i&&chain[i-1][1]!==a)throw new Error('Encaixe inválido');
 }
}

export function createBody(p,data,notes,batch){
 validateChain([[2,3],[3,5]]);
 validateChain([[0,2],[2,4],[4,6]]);
 let s;
 if(batch===1){
  s=page(p,1,'Decidir com as outras mãos escondidas','Dominó duplo-seis, partidas individuais de 2 a 4 jogadores');
  domino(s,78,244,154,6,6);
  t(s,'28 peças',83,435,340,60,36,true,P.green);
  t(s,'De 5 até 28 ÷ jogadores¹\nCom ou sem compra\nVitória individual',83,516,370,108,21,false,P.muted);
  t(s,'O que a IA percebe',538,216,665,50,26,true);
  t(s,'Própria mão, mesa, contagens\ne histórico público',538,279,650,95,25);
  t(s,'O que ela decide',538,399,665,50,26,true);
  t(s,'Peça e ponta para jogar\nComprar ou passar quando necessário',538,461,665,100,25);
  footer(s,'¹ Máximo inteiro. Sem encaixe: comprar até encontrar encaixe ou esgotar o monte. Fonte: regras do projeto.');cues(s,notes[1]);

  s=page(p,2,'Uma partida, várias estratégias','O motor concentra as regras e valida cada ação',true);
  const sections=[['Interface','Tkinter ou terminal\nConfiguração da partida\nEntrada e visualização'],['Motor','Estado e ações legais\nHistórico público\nFim e placar da rodada'],['Agentes','Um objeto por bot\nDecisão independente\nMesma API de ações']];
  sections.forEach(([title,body],i)=>{const x=64+i*414;domino(s,x,228,47,i+1,i+1);t(s,title,x,318,335,55,28,true,P.cream);t(s,body,x,395,350,140,22,false,P.pale);if(i<2)s.shapes.add({name:'Fluxo de ações',geometry:'rightArrow',position:{left:x+310,top:240,width:70,height:22},fill:P.gold,line:none});});
  t(s,'A GUI calcula a decisão em uma cópia e aplica o resultado na thread principal',64,595,1150,60,21,true,P.cream);
  footer(s,'Fonte: arquitetura do projeto, interfaces e motor compartilhado.',true);cues(s,notes[2]);

  s=page(p,3,'Quatro maneiras de escolher uma jogada','Referências simples, busca adversarial e simulação');
  const strategies=[['Aleatório','Sorteia peça e ponta válidas','Referência de baixo custo'],['Guloso','Prioriza duplas e maior soma','Heurística imediata'],['Busca','2 jogadores: Minimax e Alfa-Beta','3 ou 4 jogadores: Maxⁿ'],['Monte Carlo','PIMC com mãos hipotéticas','Rollouts com política 80% gulosa']];
  strategies.forEach(([title,a,b],i)=>{const y=218+i*105;domino(s,65,y+4,37,i+1,i+1);t(s,title,175,y,280,48,25,true);t(s,a,475,y,720,43,22);t(s,b,475,y+44,720,38,18,false,P.muted);});
  footer(s,'Busca e simulação têm limites. Fontes: código do grupo, AIMA, Sturtevant e Korf (2000).');cues(s,notes[3]);

  s=page(p,4,'O histórico reduz as possibilidades','Exemplo: o adversário compra quando as pontas são 2 e 5',true);
  domino(s,64,241,105,2,3);domino(s,277,241,105,3,5);
  t(s,'2',65,371,150,58,32,true,P.gold);t(s,'5',446,371,100,58,32,true,P.gold);
  t(s,'Pontas disponíveis',64,437,440,45,23,true,P.cream);
  t(s,'As mãos reais continuam ocultas',64,503,445,74,23,false,P.pale);
  t(s,'Antes de comprar',636,224,570,48,25,true,P.cream);
  t(s,'Faltava encaixe com 2 ou 5',636,286,570,65,23,false,P.pale);
  t(s,'Depois de comprar',636,377,570,48,25,true,P.cream);
  t(s,'Pode adquirir esses números.\nA hipótese precisa ser atualizada.',636,438,570,95,23,false,P.pale);
  t(s,'Busca: até 6 distribuições por decisão. Monte Carlo: hipóteses nas simulações.',64,602,1150,48,20,true,P.cream);
  footer(s,'Hipóteses conjuntas respeitam contagens e restrições. Fonte: amostragem e histórico público.',true);cues(s,notes[4]);
 }
 if(batch===2){
  s=page(p,5,'Como comparamos os agentes','20 seeds, cinco peças iniciais e lugares balanceados');
  t(s,'1.120',64,233,650,140,86,true,P.green);
  t(s,'partidas completas',69,393,610,60,30);
  t(s,'20.381 ações registradas',69,492,610,60,25,true);
  domino(s,915,215,95,2,4);
  t(s,'Seis cenários',742,354,475,50,26,true);
  t(s,'2, 3 e 4 jogadores\nCom e sem monte\nRotações cíclicas entre agentes distintos',742,418,475,154,23);
  t(s,'Busca: profundidade 3, até 6 hipóteses, 2.500 nós\nMonte Carlo: até 20 simulações por ação. Ambos com orçamento de 0,2 s.',64,588,1150,66,18,false,P.muted);
  footer(s,'Experimento de 05/12/2026. Windows e Python 3.13.17. Fonte: comparação final do grupo.');cues(s,notes[5]);

  s=page(p,6,'A compra muda a liderança','Taxa de vitória por participação (%), com 20 seeds por cenário');
  for(const [n,x] of [[2,64],[4,675]]){
   t(s,`${n} jogadores`,x,211,530,42,24,true);
   chart(s,x,267,540,303,['Aleatório','Guloso','Busca','Monte Carlo'],[false,true].map((stock,i)=>({name:stock?'Com monte':'Sem monte',values:data.rows.filter(r=>r.players===n&&r.stock===stock).map(r=>+r.win_rate_pct.toFixed(1)),fill:i?P.gold:P.green})),80);
  }
  t(s,'A liderança varia por cenário. Diferenças pequenas exigem cautela.',64,610,1150,46,23,true,P.green);
  footer(s,'Empates não contam como vitória. Os agentes nem sempre participam da mesma partida. Fonte: experimento final.');cues(s,notes[6]);

  s=page(p,7,'Tempo médio de decisão','Milissegundos por ação nos cenários com monte',true);
  chart(s,64,224,788,350,['2 jogadores','3 jogadores','4 jogadores'],['Busca','Monte Carlo'].map((agent,i)=>({name:agent,values:data.rows.filter(r=>r.stock&&r.agent===agent).map(r=>+r.mean_ms.toFixed(2)),fill:i?P.gold:'#A5C9B6'})),12,true);
  t(s,'Monte Carlo',917,246,300,52,25,true,P.cream);
  t(s,'Menor tempo médio\nnesta configuração',917,310,300,88,22,false,P.pale);
  t(s,'Aleatório e Guloso\nMédia < 0,01 ms',917,454,300,95,22,true,P.cream);
  t(s,'Tempo depende da máquina e do orçamento. Inclui compras e passes.',64,611,1150,44,21,false,P.cream);
  footer(s,'Nós de árvore e passos de rollout são unidades diferentes. Fonte: medição externa do experimento final.',true);cues(s,notes[7]);
 }
 if(batch===3){
  s=page(p,8,'O jogo em funcionamento','Modo humano com mãos adversárias ocultas');
  box(s,60,213,850,437,P.deep,'#D6D8CA',8);
  s.images.add({path:'C:/Projetos/domino-project/presentation/gui_cursor_normal.png',alt:'Captura do jogo, com limpeza visual do brilho do cursor',fit:'contain',position:{left:66,top:218,width:838,height:427}});
  t(s,'144',953,233,260,104,64,true,P.green);
  t(s,'testes aprovados',956,349,260,68,23,true);
  t(s,'Pausa e passo único\nPartidas completas\nBots independentes\nHipóteses válidas',956,460,260,163,21,false,P.muted);
  footer(s,'Fonte: interface revisada e validação do projeto.');cues(s,{notes:notes[8].notes+'\nCaptura original gui_validada.png, com limpeza visual do brilho do cursor em gui_cursor_normal.png.'});

  s=page(p,9,'O que aprendemos com o projeto','Comparar agentes exige observar as regras e a informação disponível',true);
  t(s,'Entregamos',64,233,500,50,29,true,P.cream);
  t(s,'Motor, terminal e interface gráfica\nQuatro estratégias independentes\nInferência pelo histórico público\nDados e gráficos para comparação',64,315,540,190,24,false,P.pale);
  t(s,'Limites e próximos estudos',697,233,510,50,27,true,P.cream);
  t(s,'Hipóteses e horizonte limitados\nSem garantia de melhor jogada\nAmpliar seeds e configurações\nDuplas fora desta versão',697,315,510,190,24,false,P.pale);
  domino(s,64,566,56,0,2);domino(s,178,566,56,2,4);domino(s,292,566,56,4,6);
  t(s,'A força de uma IA depende do cenário em que ela joga',482,571,727,70,25,true,P.cream);
  footer(s,'Fontes: código e comparação do grupo, AIMA, Sturtevant e Korf (2000).',true);cues(s,notes[9]);
 }
}
