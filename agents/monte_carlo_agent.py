from __future__ import annotations

import random
from time import perf_counter

from agents.base import BaseAgent
from domino import rules
from domino.actions import DrawAction, PassAction, PlayAction
from domino.game import Game
from domino.player import Player
from domino.tile import Tile


class MonteCarloAgent(BaseAgent):
    """Agente PIMC (Perfect Information Monte Carlo) com inferência de restrições
    pelo histórico público, rollout semi-guloso e construção leve de estado.
    """

    def __init__(self, simulations: int = 50, rollout_greedy_prob: float = 0.8, seed: int | None = None):
        """
        :param simulations: Número de partidas simuladas para cada jogada candidata.
        :param rollout_greedy_prob: Probabilidade de usar escolha heurística no rollout.
        :param seed: Semente opcional para reprodutibilidade.
        """
        super().__init__()
        self.simulations = simulations
        self.rollout_greedy_prob = rollout_greedy_prob
        self.rng = random.Random(seed)
        self.last_stats: dict = {}

    def choose_play(self, game: Game, playable: list[int]) -> PlayAction:
        start = perf_counter()
        player = game.current_player
        my_index = game.current_player_index
        n_players = len(game.players)

        candidate_actions: list[PlayAction] = []
        for idx in playable:
            tile = player.tiles[idx]
            if not game.table.tiles_deque:
                candidate_actions.append(PlayAction(tile_index=idx, side="right"))
            else:
                if rules.can_place(tile, game.table, "left"):
                    candidate_actions.append(PlayAction(tile_index=idx, side="left"))
                if rules.can_place(tile, game.table, "right"):
                    candidate_actions.append(PlayAction(tile_index=idx, side="right"))

        if len(candidate_actions) == 1:
            self.last_stats = {
                "rollouts": 0,
                "nodes": 0,
                "win_rate": 1.0,
                "seconds": perf_counter() - start,
            }
            return candidate_actions[0]

        known_tiles = list(game.table.tiles_deque) + list(player.tiles)
        unknown_tuples = [
            (a, b)
            for a in range(7)
            for b in range(a, 7)
            if Tile((a, b)) not in known_tiles
        ]

        opponent_counts = [len(p.tiles) for p in game.players]
        constraints = {
            idx: self._compute_hand_constraints(game, idx, opponent_counts[idx])
            for idx in range(n_players)
            if idx != my_index
        }

        best_action = candidate_actions[0]
        best_score = (-1.0, float("-inf"))
        total_rollouts = 0
        total_steps = 0

        for action in candidate_actions:
            wins = 0.0
            point_margin_sum = 0.0

            for _ in range(self.simulations):
                sim_game = self._determinize_light_game(
                    game, my_index, unknown_tuples, constraints
                )
                sim_game.apply_action(action)
                steps = self._rollout(sim_game)

                total_rollouts += 1
                total_steps += steps

                my_pts = sim_game.players[my_index].get_tile_points()
                min_opp_pts = min(
                    p.get_tile_points()
                    for i, p in enumerate(sim_game.players)
                    if i != my_index
                )
                point_margin_sum += (min_opp_pts - my_pts)

                if sim_game.winner is not None:
                    if sim_game.players.index(sim_game.winner) == my_index:
                        wins += 1.0
                else:
                    #meia vitória quando empata
                    wins += 0.5

            win_rate = wins / self.simulations
            avg_margin = point_margin_sum / self.simulations
            score = (win_rate, avg_margin)

            if score > best_score:
                best_score = score
                best_action = action

        self.last_stats = {
            "rollouts": total_rollouts,
            "nodes": total_steps,
            "win_rate": best_score[0],
            "seconds": perf_counter() - start,
        }
        return best_action

    @staticmethod
    def _compute_hand_constraints(
        game: Game, player_index: int, hand_size: int
    ) -> list[tuple[frozenset[int], int]]:
        """Deduz limites superiores de peças com certos números a partir de compras e passes."""
        draws = 0
        played: list[tuple[int, int]] = []
        limits: dict[frozenset[int], int] = {}

        for event in reversed(game.public_history):
            if event.player_index != player_index:
                continue
            if event.kind == "play" and event.tile is not None:
                played.append(event.tile)
            elif event.kind in ("draw", "pass"):
                if event.kind == "draw":
                    draws += 1
                numbers = frozenset(n for n in event.endpoints if n is not None)
                if numbers:
                    maximum = max(0, draws - sum(bool(numbers.intersection(t)) for t in played))
                    limits[numbers] = min(limits.get(numbers, maximum), maximum)

        return [(nums, lim) for nums, lim in limits.items() if lim < hand_size]

    def _determinize_light_game(
        self,
        game: Game,
        my_index: int,
        unknown_tuples: list[tuple[int, int]],
        constraints: dict[int, list[tuple[frozenset[int], int]]],
    ) -> Game:
        """Constrói uma cópia leve do jogo respeitando as restrições deduzidas."""
        pool = unknown_tuples.copy()
        n_players = len(game.players)
        opp_indices = [i for i in range(n_players) if i != my_index]

        def valid_hand(hand: list[tuple[int, int]], restrictions: list[tuple[frozenset[int], int]]) -> bool:
            return all(
                sum(bool(nums.intersection(t)) for t in hand) <= lim
                for nums, lim in restrictions
            )

        assigned: dict[int, list[tuple[int, int]]] = {}
        rest_pool: list[tuple[int, int]] = []

        # amostragem por rejeição rápida
        for _ in range(48):
            self.rng.shuffle(pool)
            cursor = 0
            ok = True
            temp_assigned: dict[int, list[tuple[int, int]]] = {}

            for idx in opp_indices:
                size = len(game.players[idx].tiles)
                hand = pool[cursor : cursor + size]
                cursor += size
                if not valid_hand(hand, constraints[idx]):
                    ok = False
                    break
                temp_assigned[idx] = hand

            if ok:
                assigned = temp_assigned
                rest_pool = pool[cursor:]
                break
        else:
            # fallback uniforme caso restrições sejam muito apertadas
            self.rng.shuffle(pool)
            cursor = 0
            for idx in opp_indices:
                size = len(game.players[idx].tiles)
                assigned[idx] = pool[cursor : cursor + size]
                cursor += size
            rest_pool = pool[cursor:]

        sim = Game()
        sim.has_stock = game.has_stock
        sim.pull_one = game.pull_one
        sim.current_player_index = my_index

        sim.players = []
        for i, p in enumerate(game.players):
            if i == my_index:
                tiles = [Tile((t.left_side, t.right_side)) for t in p.tiles]
            else:
                tiles = [Tile(tup) for tup in assigned[i]]
            sim.players.append(Player(p.name, tiles))

        stock_size = len(game.stock)
        sim.stock = [Tile(tup) for tup in rest_pool[:stock_size]]

        sim.table.tiles_deque.extend(
            Tile((t.left_side, t.right_side)) for t in game.table.tiles_deque
        )
        sim.table.left_side = game.table.left_side
        sim.table.right_side = game.table.right_side

        return sim

    def _rollout(self, sim_game: Game) -> int:
        """Simula a partida até o término usando política semi-gulosa (ε-greedy)."""
        steps = 0
        while not sim_game.round_over:
            steps += 1
            curr_player = sim_game.current_player
            playable = rules.get_playable_indices(curr_player, sim_game.table)

            if not playable:
                if sim_game.has_stock and sim_game.stock:
                    action = DrawAction()
                else:
                    action = PassAction()
            else:
                if len(playable) > 1 and self.rng.random() < self.rollout_greedy_prob:
                    #prioriza carroças e peças de maior soma
                    idx = max(
                        playable,
                        key=lambda i: (
                            curr_player.tiles[i].is_double,
                            sum(curr_player.tiles[i]),
                        ),
                    )
                else:
                    idx = self.rng.choice(playable)

                tile = curr_player.tiles[idx]
                if not sim_game.table.tiles_deque:
                    side = "right"
                else:
                    valid_sides = [
                        s
                        for s in ("left", "right")
                        if rules.can_place(tile, sim_game.table, s)
                    ]
                    side = self.rng.choice(valid_sides)
                action = PlayAction(tile_index=idx, side=side)

            sim_game.apply_action(action)

        return steps

    def select_side(self, tile: Tile, table) -> str:
        return self.rng.choice(["left", "right"])