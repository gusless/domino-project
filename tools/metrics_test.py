from __future__ import annotations

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import csv
import json
from pathlib import Path
import random
import statistics
import time

from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.monte_carlo_agent import MonteCarloAgent
from agents.random_agent import RandomAgent
from domino import rules
from domino.actions import Action, DrawAction, PassAction, PlayAction
from domino.game import Game


REPORTS_DIR = Path("reports")


def _criar_pool():
    return {
        "Aleatório": lambda: RandomAgent(),
        "Guloso": lambda: GreedyAgent(),
        "Minimax": lambda: MinimaxAgent(),
        "Monte Carlo": lambda: MonteCarloAgent(simulations=20),
    }


def _extrair_telemetria(agente, jogo: Game, acao: Action) -> dict:
    """Extrai métricas internas de busca e qualidade de cada agente."""
    jogador = jogo.current_player
    pontos_mao = jogador.get_tile_points()

    if isinstance(agente, MinimaxAgent):
        stats = getattr(agente, "last_stats", {}) or {}
        return {
            "nos_expandidos": int(stats.get("nodes", 0)),
            "podas": int(stats.get("cutoffs", 0)),
            "amostras_rollouts": int(stats.get("samples", 0)),
            "estrategia": str(stats.get("strategy", "minimax")),
            "custo_heuristico": float(pontos_mao),
        }

    if isinstance(agente, MonteCarloAgent):
        stats = getattr(agente, "last_stats", {}) or {}
        return {
            "nos_expandidos": int(stats.get("nodes", 0)),
            "podas": 0,
            "amostras_rollouts": int(stats.get("rollouts", 0)),
            "estrategia": "pimc_mc",
            "custo_heuristico": float(pontos_mao),
        }

    playable = rules.get_playable_indices(jogador, jogo.table)
    if isinstance(agente, GreedyAgent):
        custo = float(sum(jogador.tiles[acao.tile_index])) if isinstance(acao, PlayAction) else 0.0
        return {
            "nos_expandidos": len(playable),
            "podas": 0,
            "amostras_rollouts": 0,
            "estrategia": "greedy",
            "custo_heuristico": custo,
        }

    return {
        "nos_expandidos": len(playable),
        "podas": 0,
        "amostras_rollouts": 0,
        "estrategia": "random",
        "custo_heuristico": float(pontos_mao),
    }


def _tipo_acao(acao: Action) -> str:
    if isinstance(acao, PlayAction):
        return "play"
    if isinstance(acao, DrawAction):
        return "draw"
    if isinstance(acao, PassAction):
        return "pass"
    return "unknown"


def _executar_cenario(
    cenario_id: str,
    titulo: str,
    rodadas: int,
    aleatorio: bool,
    registros_jogadas: list[dict],
) -> dict:
    pool = _criar_pool()
    nomes = list(pool.keys())

    vitorias = {nome: 0 for nome in nomes}
    participacoes = {nome: 0 for nome in nomes}
    tempos_jogada_ms = {nome: [] for nome in nomes}
    nos_por_jogada = {nome: [] for nome in nomes}
    podas_por_jogada = {nome: [] for nome in nomes}
    rollouts_por_jogada = {nome: [] for nome in nomes}
    pontos_finais_mao = {nome: [] for nome in nomes}

    empates = 0
    tempos_rodada_s = []
    turnos_por_rodada = []

    for rodada_idx in range(1, rodadas + 1):
        nomes_mesa = random.choices(nomes, k=4) if aleatorio else nomes.copy()
        agentes_config = [pool[nome]() for nome in nomes_mesa]

        for nome in nomes_mesa:
            participacoes[nome] += 1

        jogo = Game()
        jogo.start_round(n_players=4, tile_count=7, has_stock=True, pull_one=False)

        turno = 0
        inicio = time.perf_counter()

        while not jogo.round_over:
            turno += 1
            idx = jogo.current_player_index
            nome_atual = nomes_mesa[idx]
            agente_atual = agentes_config[idx]

            t0 = time.perf_counter()
            acao = agente_atual.choose_action(jogo)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            tel = _extrair_telemetria(agente_atual, jogo, acao)
            tipo = _tipo_acao(acao)

            tempos_jogada_ms[nome_atual].append(elapsed_ms)
            nos_por_jogada[nome_atual].append(tel["nos_expandidos"])
            podas_por_jogada[nome_atual].append(tel["podas"])
            rollouts_por_jogada[nome_atual].append(tel["amostras_rollouts"])

            jogo.apply_action(acao)

            registros_jogadas.append({
                "cenario": cenario_id,
                "rodada": rodada_idx,
                "turno": turno,
                "assento": idx + 1,
                "agente": nome_atual,
                "estrategia": tel["estrategia"],
                "acao": tipo,
                "nos_expandidos": tel["nos_expandidos"],
                "podas": tel["podas"],
                "amostras_rollouts": tel["amostras_rollouts"],
                "custo_heuristico": tel["custo_heuristico"],
                "pontos_restantes_mao": jogo.players[idx].get_tile_points(),
                "pecas_na_mesa": jogo.table.get_number_of_tiles(),
                "tempo_ms": round(elapsed_ms, 5),
            })

        tempos_rodada_s.append(time.perf_counter() - inicio)
        turnos_por_rodada.append(turno)

        for i, p in enumerate(jogo.players):
            pontos_finais_mao[nomes_mesa[i]].append(p.get_tile_points())

        if jogo.winner:
            vencedor_idx = jogo.players.index(jogo.winner)
            vitorias[nomes_mesa[vencedor_idx]] += 1
        else:
            empates += 1

    resumo_agentes = {}
    print("-" * 92)
    print(titulo)
    print("-" * 92)
    for nome in nomes:
        ap = participacoes[nome]
        vit = vitorias[nome]
        taxa = (vit / ap) * 100.0 if ap > 0 else 0.0

        t_list = tempos_jogada_ms[nome]
        n_list = nos_por_jogada[nome]
        p_list = podas_por_jogada[nome]
        r_list = rollouts_por_jogada[nome]
        pts_list = pontos_finais_mao[nome]

        media_ms = statistics.mean(t_list) if t_list else 0.0
        desvio_ms = statistics.pstdev(t_list) if len(t_list) > 1 else 0.0
        media_nos = statistics.mean(n_list) if n_list else 0.0
        media_podas = statistics.mean(p_list) if p_list else 0.0
        media_rollouts = statistics.mean(r_list) if r_list else 0.0
        media_pts_finais = statistics.mean(pts_list) if pts_list else 0.0

        print(
            f"{nome:12} | Vit: {vit:3}/{ap:3} ({taxa:5.2f}%) | "
            f"Tempo: {media_ms:6.2f} ms | Nós: {media_nos:7.1f} | "
            f"Podas: {media_podas:5.1f} | Pts Finais: {media_pts_finais:5.1f}"
        )

        resumo_agentes[nome] = {
            "vitorias": vit,
            "participacoes": ap,
            "taxa_vitoria_pct": round(taxa, 3),
            "tempo_medio_ms": round(media_ms, 4),
            "tempo_desvio_ms": round(desvio_ms, 4),
            "nos_expandidos_medio": round(media_nos, 2),
            "nos_expandidos_total": int(sum(n_list)),
            "podas_medias": round(media_podas, 2),
            "podas_total": int(sum(p_list)),
            "amostras_rollouts_medio": round(media_rollouts, 2),
            "pontos_finais_mao_medio": round(media_pts_finais, 2),
        }

    taxa_empate = (empates / rodadas) * 100.0
    tempo_medio_rodada = statistics.mean(tempos_rodada_s)
    turnos_medios = statistics.mean(turnos_por_rodada)

    print("-" * 92)
    print(f"Partidas Trancadas s/ Vencedor Único: {taxa_empate:.2f}%")
    print(f"Média de turnos por partida:          {turnos_medios:.1f} turnos")
    print(f"Tempo médio por partida completa:     {tempo_medio_rodada:.4f} segundos\n")

    return {
        "titulo": titulo,
        "rodadas": rodadas,
        "empates": empates,
        "taxa_empate_pct": round(taxa_empate, 3),
        "turnos_medios_partida": round(turnos_medios, 2),
        "tempo_medio_partida_s": round(tempo_medio_rodada, 4),
        "agentes": resumo_agentes,
    }


def salvar_resultados(resumos: dict, registros_jogadas: list[dict]) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    json_path = REPORTS_DIR / "benchmark_resume.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(resumos, f, ensure_ascii=False, indent=2)

    csv_path = REPORTS_DIR / "benchmark_playouts.csv"
    if registros_jogadas:
        campos = list(registros_jogadas[0].keys())
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=campos)
            writer.writeheader()
            writer.writerows(registros_jogadas)

    print(f"Arquivos salvos em:")
    print(f"  - {json_path}")
    print(f"  - {csv_path}")


if __name__ == "__main__":
    registros_jogadas: list[dict] = []

    print("\n[1/2] Rodando 100 partidas com ASSENTOS FIXOS (1 de cada na mesa)...")
    resumo_fixo = _executar_cenario(
        cenario_id="assentos_fixos",
        titulo="MÉTRICAS - ASSENTOS FIXOS",
        rodadas=100,
        aleatorio=False,
        registros_jogadas=registros_jogadas,
    )

    print("[2/2] Rodando 200 partidas com MESAS ALEATÓRIAS (com reposição)...")
    resumo_aleatorio = _executar_cenario(
        cenario_id="mesas_aleatorias",
        titulo="MÉTRICAS - MESAS ALEATÓRIAS (COM REPOSIÇÃO)",
        rodadas=200,
        aleatorio=True,
        registros_jogadas=registros_jogadas,
    )

    salvar_resultados(
        {
            "assentos_fixos": resumo_fixo,
            "mesas_aleatorias": resumo_aleatorio,
        },
        registros_jogadas,
    )