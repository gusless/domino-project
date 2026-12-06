# Validação e comparação final — 5 de dezembro de 2026

## O que foi corrigido

- GUI: mãos e somas de pontos adversárias ocultas no modo humano; revelação restrita à observação ou fim da rodada.
- GUI: cancelamento de agendamentos ao pausar; passo único permanece pausado; ações antigas não atravessam trocas de rodada/tela.
- GUI: análise em trabalhador separado, sobre cópia do estado, sem executar Tkinter fora da thread principal.
- Monte Carlo: embaralhamento inicial garante diversidade das hipóteses mesmo sem restrições; teste específico de diversidade e reprodutibilidade por seed. Hipóteses conjuntas respeitam restrições também no fallback; orçamento de tempo; comparação somente de lotes completos; métricas reiniciadas em compras e passes; ação forçada não informa vitória simulada de 100%.
- Testes antigos adaptados à escolha inicial de interface; CLI oferece Monte Carlo; dependências de desenvolvimento e análise declaradas.
- Benchmark, gráficos e documentação reproduzíveis, sem sobrescrever experimentos históricos.

## Método

1.120 partidas completas: 480 de dois jogadores, 480 de três e 160 de quatro.
20 seeds (20261205 a 20261224), cinco peças por jogador e compra repetida quando
habilitada. Para cada quantidade, cenários com e sem monte. Todas as combinações
de agentes distintos, em rotações cíclicas para equilibrar lugares. A distribuição
inicial é reutilizada pela seed; não cobrimos todas as permutações nem mesas com
agentes repetidos. Estratégias: Aleatório, Guloso, Busca e Monte Carlo.

Busca: profundidade 3, até 6 hipóteses, 2.500 nós e 0,2 s por decisão. Minimax/
Alfa-Beta para dois, Max-n para três/quatro. Monte Carlo: até 20 simulações por
ação, política gulosa com probabilidade 0,8 e 0,2 s. O padrão da aplicação para
Monte Carlo é 50, portanto estes resultados comparam as configurações declaradas,
não toda parametrização possível. Ambiente: Windows, Python 3.13.17.

Foram registradas 20.381 ações: 14.448 jogadas, 4.487 compras e 1.446 passes.
O tempo é medido externamente por ação, incluindo compras e passes. Duração do
experimento: 60,4 s nesta máquina; não é uma previsão para outros computadores.

## Taxa de vitória (%)

| Jogadores | Monte | Participações por agente | Aleatório | Guloso | Busca | Monte Carlo |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | Não | 120 | 42,5 | 49,2 | 45,8 | **61,7** |
| 2 | Sim | 120 | 35,0 | 45,0 | **61,7** | 56,7 |
| 3 | Não | 180 | 29,4 | 31,1 | 32,8 | **36,7** |
| 3 | Sim | 180 | 25,0 | 33,3 | 31,7 | **43,3** |
| 4 | Não | 80 | 18,8 | 23,8 | 23,8 | **30,0** |
| 4 | Sim | 80 | 16,3 | 30,0 | **32,5** | 18,8 |

**Não há vencedor universal.** Com dois jogadores, a liderança descritiva passa
de Monte Carlo sem monte para Busca com monte. Em três jogadores, Monte Carlo lidera nos dois cenários. O Guloso supera
a Busca em algumas configurações, mesmo sem explorar uma árvore. As diferenças pequenas não demonstram
superioridade estatística, especialmente com só 20 seeds independentes.

Percentuais não somam 100% entre estratégias: em dois/três jogadores elas nem
sempre participam da mesma partida. Empates também não contam como vitória.
Cada taxa usa as participações da própria estratégia como denominador.

## Tempo médio por ação (ms)

| Jogadores | Monte | Busca | Monte Carlo |
| --- | --- | ---: | ---: |
| 2 | Não | 10,053 | 2,584 |
| 2 | Sim | 6,411 | 2,624 |
| 3 | Não | 10,537 | 3,364 |
| 3 | Sim | 7,658 | 3,601 |
| 4 | Não | 11,323 | 4,293 |
| 4 | Sim | 9,522 | 4,082 |

Aleatório e Guloso tiveram médias menores que 0,01 ms. Esses tempos muito
pequenos são sensíveis à medição e à máquina. Monte Carlo com 20 simulações
foi mais rápido em média que Busca nos seis cenários; isso não prova melhor
qualidade nem menor latência de pior caso. JSON inclui mediana, P95 e máximo.
Nós de árvore e passos de rollout têm significados diferentes: não comparar
seus totais como se fossem custo equivalente.

## Incerteza e arquivos

Score experimental vale 1 por vitória, 0,5 por empate e 0 por derrota. O gráfico
de score inclui intervalo exploratório de 95%, com 2.000 reamostragens por
blocos de seed. Preserva a dependência interna das partidas da mesma seed;
não é intervalo da taxa de vitória nem teste de diferença entre agentes.

- `games.csv`: uma linha por participante por partida.
- `decisions.csv`: uma linha por ação executada, tempo e métricas separadas.
- `benchmark_summary.json`: parâmetros, ambiente e resultados completos.
- `charts/win_rate_pct.png` e `.svg`: vitórias por cenário.
- `charts/mean_ms.png` e `.svg`: tempos, em escala logarítmica.
- `charts/mean_score.png` e `.svg`: score e intervalos.

Reproduzir: comandos do README. Seeds controlam os sorteios; interrupções por
tempo e variação de máquina podem mudar decisões, tempos e resultados. Evitar
comparar um novo experimento com estas tabelas sem conferir os parâmetros.

## Validação e limites de entrega

144 testes automatizados aprovados, incluindo motor, privacidade, inferências,
isolamento de bots, limites, CLI e controles da GUI. Partidas completas com
2/3/4 jogadores e com/sem monte estão cobertas. A inspeção visual confirmou
início, jogada humana, resposta das IAs, privacidade e partida de quatro IAs
concluída. A lógica de pausa, passo e descarte de resultados também tem testes.

Verificação adicional: seis partidas completas via `main.py` no terminal
(Busca/Monte Carlo × 2/3/4 jogadores, com monte), instalação local com `pip install .`
e conferência de sintaxe Python 3.10. Execução realizada no Python 3.13.17;
não foi executada outra versão do interpretador. Na GUI real também foram
conferidos pausa, passo único e nova rodada com manutenção do placar. A mensagem
de vitória antiga foi corrigida para não permanecer na nova rodada.

Não é prova de ausência de todo erro. Busca limitada e determinização podem
escolher uma ação inferior. Duplas, treinamento e conhecimento exato de mãos
ocultas ficam fora do escopo. A rubrica detalhada do professor não foi fornecida;
confirmar aderência acadêmica e nomes/créditos antes da apresentação. Código,
dados e material foram preparados para revisão local, sem commit ou push.

### Conferência antes do commit

Após a revisão, o embaralhamento inicial do Monte Carlo foi corrigido e a suíte
passou com 144 testes, incluindo diversidade das mãos e do monte hipotéticos e
reprodução pela mesma seed. As 1.120 partidas foram refeitas; as tabelas, gráficos,
roteiro e apresentação foram atualizados para esta execução. O resumo JSON foi
recalculado a partir dos CSVs e conferido. A instalação local e as seis partidas
de terminal passaram novamente. `git fetch origin` confirmou a base local e
`origin/main` no commit `98c8d2b`; não há arquivos em conflito. Nenhum commit,
push ou merge foi realizado nesta validação.
