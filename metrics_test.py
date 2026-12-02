import random
import time
from domino.game import Game
from agents.random_agent import RandomAgent
from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.monte_carlo_agent import MonteCarloAgent


def _criar_pool():
    return {
        "Aleatório": lambda: RandomAgent(),
        "Guloso": lambda: GreedyAgent(),
        "Minimax": lambda: MinimaxAgent(),
        "Monte Carlo": lambda: MonteCarloAgent(simulations=20),
    }


def _imprimir_relatorio(titulo, nomes, vitorias, participacoes, tempos_jogada, empates, rodadas, tempos_rodada):
    tempo_medio_rodada = sum(tempos_rodada) / len(tempos_rodada)
    print("-" * 64)
    print(titulo)
    print("-" * 64)
    for nome in nomes:
        ap = participacoes[nome]
        vit = vitorias[nome]
        taxa = (vit / ap) * 100 if ap > 0 else 0.0
        ms = (sum(tempos_jogada[nome]) / len(tempos_jogada[nome])) * 1000 if tempos_jogada[nome] else 0.0
        print(f"{nome:13} | Vitórias: {vit:3}/{ap:3} ({taxa:5.2f}%) | Tempo/jogada: {ms:7.3f} ms")
    print("-" * 64)
    print(f"Partidas Trancadas s/ Vencedor Único: {(empates / rodadas) * 100:.2f}%")
    print(f"Tempo médio por partida completa:     {tempo_medio_rodada:.4f} segundos\n")


def executar_torneio_fixo(rodadas=100):
    print(f"\n[1/2] Rodando {rodadas} partidas com ASSENTOS FIXOS (1 de cada na mesa)...")
    nomes_mesa = ["Aleatório", "Guloso", "Minimax", "Monte Carlo"]
    pool = _criar_pool()

    vitorias = {nome: 0 for nome in nomes_mesa}
    tempos_jogada = {nome: [] for nome in nomes_mesa}
    empates = 0
    tempos_rodada = []

    for _ in range(rodadas):
        agentes_config = [pool[nome]() for nome in nomes_mesa]
        jogo = Game()
        jogo.start_round(n_players=4, tile_count=7, has_stock=True, pull_one=False)

        inicio = time.perf_counter()
        while not jogo.round_over:
            idx = jogo.current_player_index
            nome_atual = nomes_mesa[idx]

            t0 = time.perf_counter()
            acao = agentes_config[idx].choose_action(jogo)
            t1 = time.perf_counter()

            tempos_jogada[nome_atual].append(t1 - t0)
            jogo.apply_action(acao)

        tempos_rodada.append(time.perf_counter() - inicio)

        if jogo.winner:
            vencedor_idx = jogo.players.index(jogo.winner)
            vitorias[nomes_mesa[vencedor_idx]] += 1
        else:
            empates += 1

    _imprimir_relatorio(
        "MÉTRICAS - ASSENTOS FIXOS",
        nomes_mesa,
        vitorias,
        {n: rodadas for n in nomes_mesa},
        tempos_jogada,
        empates,
        rodadas,
        tempos_rodada,
    )


def executar_torneio_aleatorio(rodadas=200):
    print(f"[2/2] Rodando {rodadas} partidas com MESAS ALEATÓRIAS (com reposição)...")
    pool = _criar_pool()
    nomes = list(pool.keys())

    vitorias = {nome: 0 for nome in nomes}
    participacoes = {nome: 0 for nome in nomes}
    tempos_jogada = {nome: [] for nome in nomes}
    empates = 0
    tempos_rodada = []

    for _ in range(rodadas):
        nomes_mesa = random.choices(nomes, k=4)
        agentes_config = [pool[nome]() for nome in nomes_mesa]

        for nome in nomes_mesa:
            participacoes[nome] += 1

        jogo = Game()
        jogo.start_round(n_players=4, tile_count=7, has_stock=True, pull_one=False)

        inicio = time.perf_counter()
        while not jogo.round_over:
            idx = jogo.current_player_index
            nome_atual = nomes_mesa[idx]

            t0 = time.perf_counter()
            acao = agentes_config[idx].choose_action(jogo)
            t1 = time.perf_counter()

            tempos_jogada[nome_atual].append(t1 - t0)
            jogo.apply_action(acao)

        tempos_rodada.append(time.perf_counter() - inicio)

        if jogo.winner:
            vencedor_idx = jogo.players.index(jogo.winner)
            vitorias[nomes_mesa[vencedor_idx]] += 1
        else:
            empates += 1

    _imprimir_relatorio(
        "MÉTRICAS - MESAS ALEATÓRIAS (COM REPOSIÇÃO)",
        nomes,
        vitorias,
        participacoes,
        tempos_jogada,
        empates,
        rodadas,
        tempos_rodada,
    )


if __name__ == "__main__":
    executar_torneio_fixo(100)
    executar_torneio_aleatorio(200)