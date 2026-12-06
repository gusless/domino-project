"""Comparação balanceada e reproduzível para a entrega acadêmica."""

from __future__ import annotations

import argparse
import csv
from itertools import combinations
import json
import platform
from pathlib import Path
import random
import statistics
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents import RandomAgent, GreedyAgent, MinimaxAgent, MonteCarloAgent
from domino.actions import DrawAction, PassAction, PlayAction
from domino.game import Game

NAMES = ("Aleatório", "Guloso", "Busca", "Monte Carlo")


def make_agent(name, seed):
    if name == "Aleatório": return RandomAgent()
    if name == "Guloso": return GreedyAgent()
    if name == "Busca": return MinimaxAgent(seed=seed)
    return MonteCarloAgent(simulations=20, seed=seed, time_limit=.2)


def percentile(values, fraction):
    values = sorted(values)
    return values[min(len(values)-1, int((len(values)-1)*fraction))] if values else 0.0


def bootstrap_score(rows):
    seeds = sorted({row["seed"] for row in rows})
    blocks = [statistics.mean(row["score"] for row in rows if row["seed"] == seed) for seed in seeds]
    if len(seeds) < 2: return [min(blocks),max(blocks)]
    rng=random.Random(2026)
    draws=sorted(statistics.mean(rng.choices(blocks,k=len(blocks))) for _ in range(2000))
    return [draws[50], draws[1949]]


def summarize(games, decisions):
    rows=[]
    for n in (2,3,4):
        for stock in (False,True):
            for name in NAMES:
                own=[g for g in games if g["players"]==n and g["stock"]==stock and g["agent"]==name]
                acts=[a for a in decisions if a["players"]==n and a["stock"]==stock and a["agent"]==name]
                times=[a["time_ms"] for a in acts]
                ci=bootstrap_score(own)
                rows.append(dict(players=n,stock=stock,agent=name,participations=len(own),
                                 wins=sum(g["winner"] for g in own),draws=sum(g["draw"] for g in own),
                                 win_rate_pct=100*sum(g["winner"] for g in own)/len(own),
                                 mean_score=statistics.mean(g["score"] for g in own),score_ci95=ci,
                                 mean_final_points=statistics.mean(g["final_points"] for g in own),
                                 decisions=len(acts),mean_ms=statistics.mean(times),median_ms=statistics.median(times),
                                 p95_ms=percentile(times,.95),max_ms=max(times),
                                 draws_actions=sum(a["action"]=="draw" for a in acts),
                                 passes=sum(a["action"]=="pass" for a in acts)))
    return rows


def write_csv(path,rows):
    with path.open("w",newline="",encoding="utf-8-sig") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def run(seeds, output):
    output.mkdir(parents=True,exist_ok=True)
    games=[];decisions=[];game_id=0;started=perf_counter()
    for n in (2,3,4):
        for stock in (False,True):
            for seed in range(seeds):
                deal_seed=20261205+seed
                for group in combinations(NAMES,n):
                    for rotation in range(n):
                        lineup=group[rotation:]+group[:rotation]
                        random.seed(deal_seed)
                        game=Game();game.start_round(n_players=n,tile_count=5,has_stock=stock,pull_one=False)
                        agents=[make_agent(name,deal_seed*31+seat) for seat,name in enumerate(lineup)]
                        game_id+=1
                        for step in range(200):
                            if game.round_over:break
                            seat=game.current_player_index;agent=agents[seat]
                            t0=perf_counter();action=agent.choose_action(game);elapsed=(perf_counter()-t0)*1000
                            stats=getattr(agent,"last_stats",{})
                            kind="play" if isinstance(action,PlayAction) else "draw" if isinstance(action,DrawAction) else "pass"
                            strategy=("minimax" if n==2 else "maxn") if isinstance(agent,MinimaxAgent) else type(agent).__name__
                            item=dict(game_id=game_id,seed=seed,players=n,stock=stock,seat=seat,agent=lineup[seat],
                                      strategy=strategy,action=kind,time_ms=elapsed,
                                      hand_points_before=game.current_player.get_tile_points(),
                                      tree_nodes=stats.get("nodes",0) if isinstance(agent,MinimaxAgent) else 0,
                                      rollout_steps=stats.get("nodes",0) if isinstance(agent,MonteCarloAgent) else 0,
                                      cutoffs=stats.get("cutoffs",0),hypotheses=stats.get("samples",0),
                                      completed_rollouts=stats.get("rollouts",0),
                                      limited=stats.get("limited",False))
                            game.apply_action(action)
                            item["hand_points_after"]=game.players[seat].get_tile_points();decisions.append(item)
                        if not game.round_over:raise RuntimeError("Limite de 200 ações excedido")
                        for seat,name in enumerate(lineup):
                            winner=game.winner is game.players[seat];draw=game.winner is None
                            games.append(dict(game_id=game_id,seed=seed,players=n,stock=stock,seat=seat,agent=name,
                                              winner=winner,draw=draw,score=1.0 if winner else .5 if draw else 0.0,
                                              final_points=game.players[seat].get_tile_points(),actions=step))
                print(f"{n} jogadores; monte={stock}; seed {seed+1}/{seeds}; {game_id} partidas",flush=True)
            # Checkpoint de dados brutos, sem sobrescrever resultados anteriores.
            write_csv(output/"games.csv",games);write_csv(output/"decisions.csv",decisions)
    result=dict(schema_version=1,seeds=seeds,seed_base=20261205,total_games=game_id,
                python=platform.python_version(),platform=platform.system(),
                config=dict(tiles_per_player=5,players=[2,3,4],stock=[False,True],pull_one=False,
                            search_depth=3,search_samples=6,search_nodes=2500,search_seconds=.2,
                            mc_simulations_per_action=20,mc_greedy_probability=.8,mc_seconds=.2),
                method="Todas combinações de estratégias distintas de tamanho N, em rotações cíclicas. Mesmas distribuições por seed e lugares balanceados. Não cobre todas as permutações nem adversários repetidos.",
                units="tree_nodes são estados da busca; rollout_steps são ações simuladas. Não são uma medida de custo equivalente. Tempo medido externamente em ms por ação, incluindo compra e passe.",
                uncertainty="Intervalos exploratórios de score médio por bootstrap em blocos de seed. Empate vale 0,5 para cada participante. Não é probabilidade de vitória nem teste de superioridade universal.",
                elapsed_seconds=perf_counter()-started,rows=summarize(games,decisions))
    (output/"benchmark_summary.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--seeds",type=int,default=20)
    parser.add_argument("--output",type=Path,default=Path("reports/final"));args=parser.parse_args()
    if args.seeds<1:parser.error("seeds deve ser positivo")
    run(args.seeds,args.output)
