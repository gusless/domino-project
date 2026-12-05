# Monte Carlo com informação oculta (PIMC)

`MonteCarloAgent` é uma estratégia individual para 2 a 4 jogadores. Não há treinamento: a cada decisão, simula partidas com mãos hipotéticas e escolhe peça e lado pelo resultado dessas simulações. Cada bot possui objeto e RNG próprios.

## Informações e inferência

Consulta somente mão própria, mesa, quantidades de peças e histórico público. As identidades das mãos adversárias e a ordem real do monte não são consultadas. Compras e passes permitem deduzir limites, revistos pelas compras e jogadas seguintes. Comprar com pontas 2 e 5 indica ausência desses números antes daquela compra; uma peça adquirida depois pode contê-los. Não é uma previsão exata da mão.

`agents/sampling.py` distribui conjuntamente as peças desconhecidas, respeitando contagens e restrições. Depois de tentativas por rejeição, usa busca limitada. Se não conseguir uma hipótese válida no orçamento, interrompe a análise; não aceita uma distribuição incompatível como fallback.

## Escolha da ação

1. Sem encaixe, compra quando permitido ou passa. Compra repetida continua até encontrar encaixe ou acabar o monte; `pull_one` é uma opção alternativa do motor.
2. Enumera as combinações legais de peça e ponta.
3. Simula um lote com uma partida por ação candidata, cada uma com uma distribuição hipotética. Somente lotes completos entram na comparação, evitando favorecer a primeira ação quando o tempo termina no meio de um lote.
4. Nos rollouts, escolhe uma jogada gulosa com probabilidade 0,8 e aleatória no restante. Isso não significa 80% de vitórias. Vitória simulada vale 1, empate 0,5 e derrota 0; a diferença de pontos desempata a avaliação das ações.
5. Retorna a melhor ação avaliada; sem lote completo, usa uma ação legal gulosa de reserva. Com apenas uma ação legal, não precisa simular.

Parâmetros padrão: até 50 simulações por ação, probabilidade gulosa 0,8 e orçamento cooperativo de 0,2 s por decisão. Cada rollout tem limite de 200 ações. O benchmark final usa 20 simulações por ação, informado no relatório. Esses orçamentos limitam custo, sem garantia de melhor jogada ou de tempo real estrito.

## Estatísticas e interface

`last_stats` é reiniciado inclusive em compras e passes. Registra rollouts concluídos, ações simuladas, lotes completos, tempo e interrupção por orçamento. `win_rate` é a média de resultado simulado da ação escolhida, incluindo meio ponto por empate; não é uma probabilidade calibrada. É `None` quando não há avaliação completa, inclusive quando a ação é forçada.

A GUI executa a análise em uma cópia do estado, fora da thread do Tkinter. Só a thread principal aplica a ação; resultados de rodadas antigas são descartados. Os bots continuam sem compartilhar dados ocultos entre si.

## Validação e resultados

Execute os testes com pytest conforme o README. A suíte inclui sentinelas que falham se o agente tentar ler peças ocultas, preservação do estado real, hipóteses restritas, limites e partidas completas de 2/3/4 jogadores.

Veja `reports/final/ANALISE.md` para a comparação de 1.120 partidas, CSVs e gráficos. Os relatórios anteriores são históricos e não foram sobrescritos.
