import copy
import random
from agents.base import BaseAgent
from domino import rules
from domino.actions import DrawAction, PassAction, PlayAction
from domino.game import Game
from domino.tile import Tile


class MonteCarloAgent(BaseAgent):
    def __init__(self, simulations: int = 50):
        """
        :param simulations: Número de partidas simuladas para cada jogada candidata.
        """
        super().__init__()
        self.simulations = simulations

    def choose_play(self, game: Game, playable: list[int]) -> PlayAction:
        player = game.current_player
        my_index = game.current_player_index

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
            return candidate_actions[0]

        known_tiles = list(game.table.tiles_deque) + list(player.tiles)
        unknown_tiles = [
            tile for tile in Game.make_tiles()
            if tile not in known_tiles
        ]

        best_action = candidate_actions[0]
        best_win_rate = -1.0

        for action in candidate_actions:
            wins = 0

            for _ in range(self.simulations):
                sim_game = self._determinize_game(game, my_index, unknown_tiles)
                sim_game.apply_action(action)
                self._rollout(sim_game)

                if sim_game.winner is not None and sim_game.players.index(sim_game.winner) == my_index:
                    wins += 1

            win_rate = wins / self.simulations
            if win_rate > best_win_rate:
                best_win_rate = win_rate
                best_action = action

        return best_action

    def _determinize_game(self, game: Game, my_index: int, unknown_tiles: list[Tile]) -> Game:
        """
        Cria uma cópia do jogo substituindo as mãos dos oponentes e o monte
        por uma distribuição aleatória das peças desconhecidas.
        """
        sim_game = copy.deepcopy(game)
        shuffled = unknown_tiles.copy()
        random.shuffle(shuffled)

        cursor = 0

        for i, p in enumerate(sim_game.players):
            if i == my_index:
                continue
            hand_size = len(p.tiles)
            p.tiles = shuffled[cursor : cursor + hand_size]
            cursor += hand_size

        stock_size = len(sim_game.stock)
        sim_game.stock = shuffled[cursor : cursor + stock_size]

        return sim_game

    def _rollout(self, sim_game: Game) -> None:
        """
        Simula o restante da partida até o fim usando jogadas aleatórias rápidas.
        """
        while not sim_game.round_over:
            curr_player = sim_game.current_player
            playable = rules.get_playable_indices(curr_player, sim_game.table)

            if not playable:
                if sim_game.has_stock and sim_game.stock:
                    action = DrawAction()
                else:
                    action = PassAction()
            else:
                idx = random.choice(playable)
                tile = curr_player.tiles[idx]
                if not sim_game.table.tiles_deque:
                    side = "right"
                else:
                    valid_sides = [
                        s for s in ("left", "right")
                        if rules.can_place(tile, sim_game.table, s)
                    ]
                    side = random.choice(valid_sides)
                action = PlayAction(tile_index=idx, side=side)

            sim_game.apply_action(action)

    def select_side(self, tile: Tile, table) -> str:
        return "right"