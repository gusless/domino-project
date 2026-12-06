# Agentes inteligentes para dominó

Projeto de Introdução à Inteligência Artificial (IMD3001, IMD/UFRN).
Partidas **individuais de 2 a 4 jogadores**, com interface Tkinter e terminal.
O professor informado pelo grupo é André Fonseca. A apresentação foi preparada
para 10 minutos; a rubrica detalhada da disciplina não foi fornecida.

---

## Executar no Windows

Requer Python 3.10+ com Tkinter (incluído no instalador usual do Python no Windows).
Na raiz do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe main.py
```

Escolha 1 ou Enter para a interface gráfica, ou 2 para o terminal. Na interface,
configure de 2 a 4 jogadores, ao menos 5 peças por mão e no máximo `28 // jogadores`.
No modo humano, P1 é humano e os demais são bots independentes. No modo de
observação IA vs IA, é possível mostrar todas as peças. No modo humano, mãos
e pontuações adversárias permanecem ocultas até o fim da rodada.

Na sua vez, selecione uma peça destacada e, quando necessário, escolha uma ponta.
Sem encaixe, compre até encontrar uma peça jogável ou esgotar o monte. A opção
avançada `pull_one` mantém compatibilidade com o motor, mas o padrão é compra
repetida. Com quatro jogadores e sete peças não sobra monte. Nesta entrega
não há duplas. Pausar congela a aplicação de ações de IA; Passo executa uma
única ação e permanece pausado. Nova Rodada preserva o placar da mesma mesa.

---

## Estratégias

| Agente | Decisão |
| --- | --- |
| Aleatório | Sorteia peça jogável e lado válido |
| Guloso | Prioriza duplas e, depois, maior soma de pontos |
| Busca | Minimax/Alfa-Beta com 2 jogadores; Max-n com 3/4 |
| Monte Carlo | PIMC, hipóteses de mãos e rollouts semigulosos |

Busca e Monte Carlo consultam somente mão própria e dados públicos. As mãos
simuladas não são as reais. Ambos usam pistas de compras/passes, com limite
de construção de hipóteses. Nenhum fallback aceita uma hipótese que viole as
restrições. Se não houver análise completa dentro do orçamento, retornam uma
ação legal de reserva. A interface usa uma cópia da partida em um trabalhador
separado e aplica resultados na thread do Tkinter, descartando resultados antigos.

O Monte Carlo usa probabilidade 0,8 de escolha gulosa nos rollouts e atribui
0,5 a um empate simulado. Isso não altera o placar real nem garante 80% de
vitórias. Orçamento cooperativo padrão de 0,2 segundo, sem garantia de tempo real.
Paranoid continua apenas como referência interna para os experimentos históricos.

---

## Modelagem PEAS do Ambiente

| Componente | Descrição no Domínio do Dominó |
| :--- | :--- |
| **P (Performance Measure)** | Vencer a rodada esvaziando a mão primeiro ou possuir a menor soma de pontos em caso de jogo trancado; minimizar a latência de decisão por jogada. |
| **E (Environment)** | Mesa de dominó com 28 peças ($[0|0]$ a $[6|6]$), monte de compras opcional, 2 a 4 jogadores. Ambiente **parcialmente observável** (mãos adversárias ocultas), **estocástico**, **sequencial**, **discreto** e **multiagente**. |
| **A (Actuators)** | Jogar uma peça válida na extremidade esquerda ou direita da mesa (`PlayAction`), comprar peça do monte (`DrawAction`) ou passar a vez (`PassAction`). |
| **S (Sensors)** | Peças na própria mão, sequência de peças abertas na mesa, quantidade de peças restantes na mão de cada oponente, tamanho do monte e histórico de jogadas/passes. |

---

## Testes

```powershell
.\.venv\Scripts\python.exe -m pip install ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests
```

A suíte usa **pytest**; `unittest discover` não é uma substituição. Os testes
cobrem motor, informação oculta, amostragem, buscas, Monte Carlo, CLI, isolamento
de bots e lógica de pausa/gerações/privacidade da GUI. A verificação visual
complementa esses testes e não equivale a testar todo o comportamento de toda máquina.

## Comparação final e gráficos

```powershell
.\.venv\Scripts\python.exe -m pip install ".[analysis]"
.\.venv\Scripts\python.exe tools\final_benchmark.py --seeds 20
.\.venv\Scripts\python.exe tools\plot_final_benchmark.py
```

Saídas em `reports/final/`: dados por partida/ação em CSV, resumo JSON e gráficos
PNG/SVG. O experimento final tem 1120 partidas, 20 seeds, 5 peças iniciais,
com/sem monte, 2/3/4 jogadores e rotações cíclicas das combinações de agentes
distintos. As posições são balanceadas, mas não testamos todas as permutações.
Tempos e resultados podem variar, sobretudo quando o orçamento de tempo é atingido.

Os gráficos incluem taxa de vitória, tempo médio por ação e score com intervalo
exploratório em blocos de seed. Score é 1 por vitória, 0,5 por empate e 0 por
derrota. Não somamos scores como se fossem vitórias nem afirmamos um vencedor
universal. Nós da árvore e passos de rollout são unidades diferentes.

`tools/metrics_test.py` e os demais scripts antigos permanecem como históricos
de experimentos específicos. Os CSV/JSON anteriores não foram sobrescritos.
O benchmark final é o caminho recomendado para a apresentação desta entrega.

## Arquitetura e material de apoio

- `domino/`: regras, estado, ações e histórico público.
- `agents/`: estratégias e distribuição conjunta de hipóteses.
- `controllers/`: seleção de ações humanas ou de agentes no terminal.
- `interfaces/`: Tkinter e CLI.
- `tools/`: experimentos e gráficos.
- `tests/`: regressões automatizadas.
- `MINIMAX.md`, `MONTE_CARLO.md`: detalhes dos algoritmos.
- `reports/final/ANALISE.md`: interpretação dos resultados finais.

A apresentação e o roteiro de fala são materiais complementares compartilhados
separadamente com o grupo; não fazem parte dos arquivos necessários para executar o jogo.

Limitações: informação oculta aproximada por determinização; inferências são
restrições necessárias, não uma reconstrução exata das mãos. Busca com horizonte
curto. Nenhum treinamento offline, pesos aprendidos ou garantia de melhor jogada.
A aceitação de Max-n no escopo acadêmico cabe ao grupo/professor.
