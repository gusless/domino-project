# Agente Monte Carlo (PIMC) com informação oculta

Execute `.venv\Scripts\python.exe main.py` na raiz do projeto para abrir a
interface gráfica (ou escolha a opção **2** para o terminal), selecione de dois
a quatro jogadores e escolha `MonteCarloAgent`. O modo é individual: cada
jogador busca a própria vitória, sem duplas. No modo IA vs IA, todas as peças
são exibidas na tela apenas para visualização do observador, enquanto cada bot
acessa estritamente as informações públicas e a própria mão. No modo humano vs
IA, P1 é humano e os demais participantes são controlados por IAs.

Cada bot recebe uma instância própria de `MonteCarloAgent`. O gerador de números
aleatórios (`self.rng`), as hipóteses determinizadas e as estatísticas de
decisão (`self.last_stats`) pertencem exclusivamente ao respectivo bot. Decidir
com P2 não altera os sorteios, as restrições deduzidas ou as métricas de P3 e
P4. O código e a política são idênticos entre instâncias; não há compartilhamento
de mãos ocultas. O histórico do motor (`game.public_history`) é público e
interpretado por cada IA a partir de seu próprio índice (`my_index`).

Com compra habilitada (`has_stock=True`), o jogador sem encaixe compra até
obter uma peça jogável ou esgotar o monte (ou apenas uma peça por turno caso
`pull_one=True` seja configurado na API do motor ou na interface gráfica). Cada
compra é registrada como uma ação pública sem revelar a identidade da peça
adquirida.

## Como decide

O agente implementa busca por simulação de Monte Carlo com determinização
(**PIMC — *Perfect Information Monte Carlo***) em tempo real, sem etapa prévia
de treinamento offline, pesos persistidos ou aprendizado supervisionado.

Quando `choose_action` é chamado:

1. **Verificação de jogadas legais (`BaseAgent.choose_action`):** Calcula os
   índices jogáveis via `rules.get_playable_indices(player, table)`. Se não
   houver encaixe, retorna `DrawAction()` quando `game.has_stock` e `game.stock`
   não está vazio, ou `PassAction()` caso contrário, sem iniciar simulações.
2. **Enumeração de ações candidatas (`choose_play`):** Gera todos os pares
   `(tile_index, side)` válidos. Se a mesa estiver vazia (`not game.table.tiles_deque`),
   gera apenas `PlayAction(tile_index=idx, side="right")` para cada peça da mão,
   evitando duplicar simulações simétricas para esquerda e direita. Caso exista
   apenas uma ação candidata (`len(candidate_actions) == 1`), retorna essa ação
   imediatamente com `rollouts=0` e `win_rate=1.0`.
3. **Extração do conjunto desconhecido:** Constrói `known_tiles` unindo as peças
   visíveis na mesa (`game.table.tiles_deque`) e a mão própria (`player.tiles`).
   Subtraindo `known_tiles` das 28 peças do conjunto duplo-seis, obtém
   `unknown_tuples`, sem consultar as listas reais `game.players[i].tiles` dos
   adversários nem `game.stock`.
4. **Determinização leve (`_determinize_light_game`):** Para cada simulação,
   embaralha `unknown_tuples` e distribui mãos hipotéticas respeitando o
   tamanho exato da mão de cada adversário (`len(game.players[idx].tiles)`) e as
   restrições deduzidas do histórico público. Em vez de clonar o objeto `Game`
   inteiro com `copy.deepcopy`, instancia um `Game` leve contendo apenas `players`,
   `stock`, `table` orientada e regras públicas (`has_stock`, `pull_one`),
   reduzindo a sobrecarga de memória e tempo de execução.
5. **Simulação até o fim da rodada (`_rollout`):** Aplica a ação candidata no
   estado determinizado e executa jogadas até `sim_game.round_over` tornar-se
   verdadeiro. Durante o rollout, os jogadores simulados seguem uma política
   $\varepsilon$-gulosa controlada por `rollout_greedy_prob`:
   * Com probabilidade `rollout_greedy_prob` (padrão `0.8`), escolhem entre as
     peças jogáveis aquela com maior tupla `(is_double, sum(tile))`, priorizando
     o descarte de buchas e peças de maior soma de pontos.
   * Com probabilidade `1 - rollout_greedy_prob` (`0.2`), escolhem
     uniformemente um índice jogável via `self.rng.choice(playable)`.
   * Quando a peça escolhida encaixa em ambas as pontas da mesa, o lado é
     sorteado uniformemente entre os lados válidos.
6. **Avaliação e critério de desempate:** Para cada ação candidata, executa
   `self.simulations` rollouts completos. Ao término de cada rollout:
   * Vitória do agente (`sim_game.winner` no índice `my_index`) soma `1.0`.
   * Empate em jogo trancado (`sim_game.winner is None`) soma `0.5`.
   * Derrota soma `0.0`.
   * Calcula-se também a margem de pontos `min_opp_pts - my_pts`, comparando os
     pontos restantes na mão do agente contra o adversário com menor pontuação
     naquela simulação.
   A ação escolhida é aquela que maximiza a tupla `(win_rate, avg_margin)`,
   utilizando a margem média de pontos como critério de desempate quando duas
   jogadas apresentam a mesma taxa de vitória estimada.

Padrões do construtor `MonteCarloAgent`: `simulations=50` (por ação candidata),
`rollout_greedy_prob=0.8` e `seed=None`. Ao final de `choose_play`, o dicionário
`self.last_stats` armazena `rollouts` (total de partidas simuladas no turno),
`nodes` (total de passos/ações simulados dentro dos rollouts), `win_rate`
estimada da ação escolhida e `seconds` gastos na decisão. O método `select_side`
utiliza `self.rng.choice(["left", "right"])` e o gerador `self.rng` aceita
`seed` para reprodutibilidade determinística em testes.

## Limitações

É uma aproximação via Monte Carlo sobre determinizações de informação perfeita
(**PIMC**), não uma solução exata para jogos estocásticos com informação
imperfeita. Dentro de cada hipótese determinizada, os participantes simulados
operam como se conhecessem as peças distribuídas naquela amostra (*strategy
fusion*), o que pode superestimar jogadas que dependeriam de conhecimento
oculto ou subestimar jogadas de coleta de informação.

A política de rollout $\varepsilon$-gulosa modela jogadores que buscam reduzir
pontos na mão e desovar buchas, mas não captura estratégias deliberadas de
bloqueio/trancamento de mesa, contagem avançada de naipes ou sacrifício tático
de pontos. Além disso, o custo computacional cresce linearmente com o número
de ações candidatas multiplicado por `simulations` e pelo número médio de
turnos restantes até o fim da rodada.

## Dedução pelo histórico público

`Game.public_history` registra índice do jogador, tipo de ação (`"play"`,
`"draw"` ou `"pass"`), pontas da mesa imediatamente antes da ação e, apenas
quando `kind == "play"`, a tupla da peça jogada. Compras nunca registram a
identidade da peça adquirida.

Em `_compute_hand_constraints`, o agente percorre `game.public_history` em
ordem reversa para cada adversário (`idx != my_index`):

* Sempre que o adversário compra (`"draw"`) ou passa (`"pass"`) diante das
  pontas `(left, right)`, deduz-se que, imediatamente antes daquele evento,
  sua mão possuía **zero** peças contendo aqueles números.
* Cada compra (`"draw"`) subsequente desse mesmo adversário pode introduzir no
  máximo `1` peça compatível com aqueles números; cada peça jogada (`"play"`)
  posteriormente contendo algum desses números consome `1` unidade desse limite.
* O limite superior para o conjunto de números ausentes é atualizado como
  `max(0, draws - played_matching)`, mantendo o menor limite observado ao longo
  do histórico (`min`). Restrições com `limit >= hand_size` são descartadas por
  serem redundantes.

Durante `_determinize_light_game`, as mãos adversárias são geradas por
amostragem por rejeição em até **48 tentativas** por simulação, descartando
qualquer distribuição em que algum adversário exceda o limite de peças
permitido para qualquer conjunto de números restritos. Caso as restrições
sejam muito restritivas e nenhuma das 48 tentativas satisfaça todas as
condições simultaneamente, o método recai em uma distribuição uniforme embaralhada
para garantir que a simulação prossiga sem travar o turno. A ordem real de
`game.stock` nunca é acessada.

## Verificação e Coleta de Métricas

* **Suíte de testes automatizados:** Execute
  `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests` na raiz do
  projeto para verificar independência entre instâncias do agente, ausência de
  mutações no objeto `Game` real durante as simulações e conformidade com as
  regras de encaixe, compra e passagem de turno.
* **Benchmark e exportação de dados:** Execute
  `.venv\Scripts\python.exe -m tools.metrics_test` para rodar os cenários de
  assentos fixos e mesas aleatórias, registrando `rollouts`, passos simulados
  (`nodes`), tempo por decisão (`tempo_ms`), taxa de vitórias e pontos
  restantes na mão em `reports/benchmark_resumo.json` e
  `reports/benchmark_jogadas.csv`.