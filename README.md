# 🁣 Agentes Inteligentes para Dominó — IMD3001

Projeto desenvolvido para a disciplina **Introdução à Inteligência Artificial (IMD3001)** do Instituto Metrópole Digital (IMD/UFRN), ministrada pelo Prof. Dr. André Fonseca.

O sistema implementa um simulador completo de Dominó em Python com arquitetura desacoplada entre ambiente, controladores e agentes autônomos, permitindo avaliar diferentes paradigmas de Inteligência Artificial (heurísticas, busca competitiva e simulação probabilística) em partidas de 2 a 4 jogadores.

---

## 📋 Sumário

- [Modelagem PEAS do Ambiente](#-modelagem-peas-do-ambiente)
- [Arquitetura do Projeto](#-arquitetura-do-projeto)
- [Agentes Implementados](#-agentes-implementados)
- [Como Executar](#-como-executar)
- [Benchmarks e Métricas de Performance](#-benchmarks-e-métricas-de-performance)
- [Testes Automatizados](#-testes-automatizados)
- [Limitações e Trabalhos Futuros](#-limitações-e-trabalhos-futuros)

---

## 🧠 Modelagem PEAS do Ambiente

| Componente | Descrição no Domínio do Dominó |
| :--- | :--- |
| **P (Performance Measure)** | Vencer a rodada esvaziando a mão primeiro ou possuir a menor soma de pontos em caso de jogo trancado; minimizar a latência de decisão por jogada. |
| **E (Environment)** | Mesa de dominó com 28 peças ($[0|0]$ a $[6|6]$), monte de compras opcional, 2 a 4 jogadores. Ambiente **parcialmente observável** (mãos adversárias ocultas), **estocástico**, **sequencial**, **discreto** e **multiagente**. |
| **A (Actuators)** | Jogar uma peça válida na extremidade esquerda ou direita da mesa (`PlayAction`), comprar peça do monte (`DrawAction`) ou passar a vez (`PassAction`). |
| **S (Sensors)** | Peças na própria mão, sequência de peças abertas na mesa, quantidade de peças restantes na mão de cada oponente, tamanho do monte e histórico de jogadas/passes. |

---

## 🏗️ Arquitetura do Projeto

A estrutura separa estritamente a lógica das regras do jogo, a interface com o usuário e a tomada de decisão dos agentes:

```text
domino-project/
├── agents/                     # Implementações dos agentes de IA
│   ├── base.py                 # Classe abstrata BaseAgent (contrato de decisão)
│   ├── random_agent.py         # Baseline: seleção aleatória uniforme
│   ├── greedy_agent.py         # Heurística gulosa (descarte de maior peso)
│   ├── minimax_agent.py        # Busca competitiva (Minimax / MaxN / Paranoid)
│   └── monte_carlo_agent.py    # Simulação probabilística (PIMC / Rollouts)
├── controllers/                # Ponte entre ambiente e jogadores (Humano vs. IA)
├── domino/                     # Núcleo do ambiente e regras do jogo
│   ├── actions.py              # Definição imutável das ações (Play, Draw, Pass)
│   ├── game.py                 # Máquina de estados da partida
│   ├── history.py              # Registro de eventos e histórico de turnos
│   ├── player.py               # Estado e mão de cada jogador
│   ├── rules.py                # Validação de jogadas e condição de fim/tranca
│   ├── table.py                # Estrutura deque das extremidades da mesa
│   └── tile.py                 # Representação das peças de dominó
├── interfaces/                 # Interface de linha de comando (CLI)
├── tools/                      # Scripts de benchmark e comparação de algoritmos
├── tests/                      # Testes unitários e de isolamento de agentes
├── reports/                    # Relatórios JSON gerados pelos benchmarks
├── main.py                     # Ponto de entrada interativo (Humano vs. IA / IA vs. IA)
├── metrics_test.py             # Avaliação comparativa (assentos fixos e aleatórios)
├── MINIMAX.md                  # Documentação técnica detalhada do agente Minimax
└── SEARCH_COMPARISON.md        # Análise comparativa entre os métodos de busca
```

---

## 🤖 Agentes Implementados

1. **Agente Aleatório (`RandomAgent`):**
   - **Abordagem:** Baseline estocástico.
   - **Funcionamento:** Escolhe uniformemente ao acaso entre as jogadas válidas disponíveis no turno. Serve como referência mínima de desempenho.

2. **Agente Guloso (`GreedyAgent`):**
   - **Abordagem:** Agente reativo baseado em heurística local.
   - **Funcionamento:** Avalia todas as peças jogáveis e seleciona aquela com maior soma de pontos (`left_side + right_side`), visando reduzir o risco de acumular pontos altos caso a partida seja trancada.

3. **Agente Minimax (`MinimaxAgent`):**
   - **Abordagem:** Busca competitiva em árvore de jogos com poda e adaptações para múltiplos jogadores (modos *MaxN* e *Paranoid*).
   - **Funcionamento:** Explora estados futuros avaliando utilidade por diferença de pontos e controle de pontas da mesa (detalhes adicionais em `MINIMAX.md`).

4. **Agente Monte Carlo (`MonteCarloAgent`):**
   - **Abordagem:** *Perfect Information Monte Carlo (PIMC)* — busca baseada em simulação probabilística.
   - **Funcionamento:** Como as mãos adversárias são ocultas, o agente identifica as peças desconhecidas, gera $N$ cenários hipotéticos válidos (*determinizações*) distribuindo essas peças entre os oponentes e executa simulações rápidas (*rollouts*) até o fim da rodada para escolher a ação com maior taxa de vitória.

---

## 🚀 Como Executar

### Pré-requisitos
- Python **3.10+** instalado (nenhuma biblioteca externa pesada é obrigatória para executar o núcleo do projeto).

### 1. Modo Interativo (Jogar contra a IA ou assistir partidas)
Execute o arquivo principal e siga as instruções no terminal para configurar número de jogadores, regras de compra e tipo de agente:

```bash
python main.py
```

### 2. Executar Avaliação Comparativa de Métricas
Para rodar o torneio automatizado comparando taxa de vitória e latência média por jogada (em milissegundos) entre os quatro agentes:

```bash
python metrics_test.py
```

O script executa duas baterias de avaliação:
1. **Assentos Fixos:** 100 partidas com exatamente um representante de cada algoritmo na mesa.
2. **Mesas Aleatórias com Reposição:** 200 partidas sorteando os 4 assentos via `random.choices`, eliminando o viés de posição na ordem dos turnos.

### 3. Ferramentas de Benchmark Específicas
Scripts adicionais disponíveis na pasta `tools/`:

```bash
python tools/compare_searches.py
python tools/compare_minimax.py
python tools/benchmark_multiplayer.py
```

---

## 📊 Benchmarks e Métricas de Performance

As métricas coletadas pelo projeto avaliam o *trade-off* entre **eficácia estratégica (Taxa de Vitória)** e **custo computacional (Tempo médio por jogada)**:

- **Agente Aleatório / Guloso:** Execução instantânea ($< 0.05\text{ ms}$ por jogada), porém limitados pela ausência de previsão de turnos futuros.
- **Agente Minimax / Monte Carlo:** Aumento expressivo na taxa de vitória em partidas de 4 jogadores, com custo computacional proporcional à profundidade da árvore (`depth`) ou ao número de simulações (`simulations`).

*(Para consultar os dados brutos das execuções anteriores, verifique os arquivos em `reports/` e a análise em `SEARCH_COMPARISON.md`.)*

---

## 🧪 Testes Automatizados

O repositório conta com uma suíte de testes em `tests/` verificando regras do jogo, histórico, CLI, independência de estado dos agentes (garantindo que simulações não alterem o estado real da partida) e algoritmos de busca:

```bash
pytest
```

*(Caso não tenha o `pytest` instalado, utilize `python -m unittest discover tests`.)*

---

## ⚠️ Limitações e Trabalhos Futuros

- **Determinização Uniforme no Monte Carlo:** Atualmente, o `MonteCarloAgent` redistribui peças desconhecidas com probabilidade uniforme. Uma evolução natural é integrar o módulo `domino/history.py` para zerar a probabilidade de um oponente possuir determinado naipe após passar ou comprar naquela ponta (*inferência bayesiana/lógica*).
- **Rollouts Heurísticos (*Heavy Playouts*):** Substituir a política aleatória durante a fase de simulação do Monte Carlo pela heurística do `GreedyAgent` para tornar as partidas simuladas mais realistas.
- **Interface Gráfica:** Expandir a camada `interfaces/` com visualização gráfica (ex: Pygame ou interface Web) mostrando em tempo real as probabilidades estimadas e os nós avaliados pelos agentes.
