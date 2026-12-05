# Roteiro de apresentação — 10 minutos

Dez slides, incluindo capa e demonstração. Distribuam as falas entre os três
integrantes durante o ensaio. Não ler todos os itens: explicar a decisão e usar
os gráficos como evidência. As notas nativas da apresentação contêm fontes e
observações. Material preparado para revisão do grupo; rubrica detalhada não fornecida.

| Slide | Tema | Duração | Tempo acumulado |
| --- | --- | ---: | --- |
| 1 | Abertura | 20 s | 0:20 |
| 2 | Regras, percepção e objetivo | 50 s | 1:10 |
| 3 | Arquitetura | 50 s | 2:00 |
| 4 | Quatro estratégias | 70 s | 3:10 |
| 5 | Informação oculta e inferência | 70 s | 4:20 |
| 6 | Experimento | 60 s | 5:20 |
| 7 | Resultados | 80 s | 6:40 |
| 8 | Tempo de decisão | 50 s | 7:30 |
| 9 | Validação e demonstração | 80 s | 8:50 |
| 10 | Limites e conclusão | 70 s | 10:00 |

## 1 — Abertura

“Somos Augusto César, Bernardo Aquino Tavares e Filipe Bandeira. Nosso projeto
compara agentes de IA em dominó. A pergunta é: como escolher uma jogada quando
as peças dos adversários estão escondidas? Vamos mostrar a implementação, a
comparação experimental e uma demonstração breve.”

## 2 — Regras e ambiente

“Usamos o dominó duplo-seis, com 28 peças, em partidas individuais de dois a
quatro jogadores. A quantidade inicial é configurável, começando em cinco e
limitada pela divisão inteira das peças entre os participantes. O objetivo é
esvaziar a mão; se o jogo bloquear, vence a menor pontuação conforme as regras
do motor. A IA percebe sua mão, a mesa, quantidades e histórico público. Suas
ações são jogar em uma ponta, comprar ou passar. É um ambiente parcialmente
observável, sequencial e multiagente. Na compra repetida, o jogador compra até
encaixar ou esgotar o monte. Com quatro jogadores e sete peças, não sobra monte.”

## 3 — Arquitetura

“Separamos o projeto em motor, interfaces e estratégias. O motor concentra as
regras, valida ações e registra compras, passes e jogadas. O terminal e o Tkinter
usam esse mesmo motor. Cada bot recebe uma instância própria do agente: decisões,
sorteios e estatísticas não são compartilhados com outro bot. Para manter os
controles da interface disponíveis, o cálculo de IA roda em um trabalhador
separado, usando uma cópia da partida. A aplicação da ação acontece na thread
do Tkinter. Ao trocar de rodada, resultados antigos são descartados.”

## 4 — Quatro estratégias

“O Aleatório sorteia uma ação válida e serve de referência simples. O Guloso
prioriza duplas e depois peças de maior pontuação, sem antecipar uma árvore
de consequências. O agente de Busca usa Minimax com Alfa-Beta para dois
jogadores: considera nossa escolha e a resposta do adversário. Alfa-Beta corta
ramos que não mudariam a escolha nesse modelo. Com três ou quatro, usa Max-n:
cada participante simulado escolhe o melhor resultado para si, sem supor uma
equipe de adversários contra nós. O Monte Carlo usa PIMC: gera mãos hipotéticas
e simula partidas para comparar as ações. Nos rollouts, a escolha é gulosa em
80% dos casos. Isso não significa 80% de chance de vitória. Não há treinamento
offline em nenhum desses agentes.”

## 5 — Informação oculta

“Uma hipótese é uma distribuição possível das peças desconhecidas, não uma
consulta à mão real. Se as pontas são 2 e 5 e alguém precisa comprar, sabemos
que, antes daquela compra, ele não tinha encaixe nesses números. Depois, pode
ter adquirido uma peça com 2 ou 5. O histórico atualiza essas restrições sem
descobrir exatamente a mão. A Busca gera até seis distribuições por decisão;
isso se renova em decisões futuras, não vale para o jogo inteiro. Monte Carlo
gera distribuições nas simulações, com outro orçamento. As peças são distribuídas
conjuntamente, respeitando quantidades e restrições. Se não houver uma hipótese
válida dentro do limite, o agente usa uma ação legal de reserva, sem aceitar uma
hipótese incompatível.”

## 6 — Experimento

“Executamos 1.120 partidas com 20 seeds, cinco peças iniciais e cenários de
dois, três e quatro jogadores, com e sem monte. Usamos combinações de estratégias
distintas e rotações cíclicas para equilibrar lugares. Reutilizamos as distribuições
por seed. A Busca ficou limitada a profundidade três, seis hipóteses, 2.500 nós
e 0,2 segundo. O Monte Carlo usou até 20 simulações por ação e o mesmo limite
de tempo; a aplicação usa 50 por padrão. Registramos 20.381 ações. Isso compara
essas configurações; não cobre todos os ajustes, todas as permutações nem mesas
com agentes repetidos.”

## 7 — Resultados

“A liderança muda conforme a regra. Em dois jogadores sem monte, Monte Carlo
venceu 61,7% de suas participações. Com monte, Busca atingiu 61,7%, contra
56,7% do Monte Carlo. Em quatro jogadores, Monte Carlo liderou sem monte, com
30%, e Busca com monte, com 32,5%. Em três jogadores, Monte Carlo liderou os
dois cenários: 36,7% sem monte e 43,3% com monte. Não há campeão universal.
Cada taxa usa as participações do próprio agente; nos cenários de dois e três,
eles nem sempre estão na mesma partida. Além disso, 20 seeds ainda são poucas
para afirmar superioridade estatística. O relatório inclui intervalos exploratórios
de score, em que vitória vale um e empate meio ponto. Esse intervalo não é o
intervalo da taxa de vitória. Os resultados orientam a comparação, sem provar
que uma estratégia sempre vencerá outra.”

## 8 — Tempo

“Nesta configuração, Monte Carlo teve menor tempo médio que Busca nos seis
cenários. O gráfico mostra os cenários com monte: cerca de 2,62 a 4,08 ms para
Monte Carlo, contra 6,41 a 9,52 ms para Busca. Aleatório e Guloso ficaram abaixo
de 0,01 ms em média. A medição inclui compras e passes, portanto não é uma
garantia de latência máxima de jogadas. Também depende da máquina e dos limites.
Mais rapidez não significa automaticamente melhor decisão. E nós de árvore e
passos de rollout são unidades diferentes, por isso comparamos tempo externo.”

## 9 — Demonstração e validação

“A suíte passou com 144 testes. Ela cobre regras, partidas completas, independência
dos bots, hipóteses, privacidade e controles da interface. Na inspeção visual,
conferimos a jogada humana, a resposta das IAs e uma partida completa de quatro
bots. Aqui o humano só vê a própria mão; na observação IA contra IA, podemos
revelar as peças para acompanhar. Isso não dá acesso extra aos agentes.”

Reservar até 40 s para mostrar uma jogada e, em observação, Pausar/Passo. Se o
tempo apertar, usar a captura do slide. Não tentar concluir uma partida inteira.

## 10 — Conclusão

“Entregamos um jogo com motor compartilhado, terminal, interface gráfica e
quatro estratégias comparáveis. Busca e simulação conseguem antecipar consequências
sem consultar as mãos reais adversárias. A inferência ajuda a restringir as
possibilidades, mas não elimina a incerteza. A profundidade, as hipóteses e o
tempo são limitados, então não garantimos sempre a melhor jogada. Duplas e
treinamento não fazem parte desta versão. Como evolução, podemos ampliar seeds,
composições de mesa e estudar o efeito dos orçamentos ou métodos próprios para
informação imperfeita. A conclusão é comparar força e custo por cenário: a regra
e a informação disponível mudam o resultado.”

## Preparar a demonstração

```powershell
cd C:\Projetos\domino-project
.\.venv\Scripts\python.exe main.py
```

Escolher interface 1, quatro jogadores, cinco peças, compra habilitada e compra
de uma peça desmarcada. Modo humano: P1 joga. Modo observação: usar agentes
por assento para comparar estratégias. Preparar a janela antes da apresentação.

## Respostas curtas para perguntas

- **Por que Max-n?** Modela os interesses individuais de mais de dois participantes; não usa Alfa-Beta comum nem garante a melhor jogada com informação oculta.
- **A IA vê minha mão?** Não. Usa contagens, peças públicas e hipóteses compatíveis.
- **Seis hipóteses no jogo todo?** Até seis por decisão da Busca. Monte Carlo tem outro orçamento.
- **Quem venceu?** A liderança variou com jogadores e compra. Não demonstramos superioridade universal.
- **A IA aprende com cada partida?** Não há treinamento ou pesos persistidos; ela usa o histórico público da rodada para inferência.
- **Por que mostrar os testes?** Para separar correção funcional de força estratégica. Testar não prova que toda decisão é ótima.

Fontes: código do grupo; `reports/final/ANALISE.md`; Russell e Norvig, AIMA,
capítulo de busca adversarial (https://aima.cs.berkeley.edu/contents.html);
Sturtevant e Korf, *On Pruning Techniques for Multi-Player Games*, 2000
(https://www.aaai.org/Papers/AAAI/2000/AAAI00-031.pdf).
