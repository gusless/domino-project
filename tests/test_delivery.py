from concurrent.futures import Future
from copy import deepcopy
import pickle
import random
from types import SimpleNamespace

import pytest

import main
from agents import MonteCarloAgent, RandomAgent
from agents.sampling import SamplingLimit
from domino.actions import DrawAction, PassAction, PlayAction
from domino.game import Game
from domino.player import Player
from domino.tile import Tile
from interfaces.cli import CLI
from interfaces.gui import DominoGUI, create_agent


class Hidden(list):
    def __iter__(self):
        raise AssertionError("Leitura de peça oculta")

    def __getitem__(self, index):
        raise AssertionError("Leitura de peça oculta")


@pytest.mark.parametrize("n", [2, 3, 4])
def test_mc_privacy_and_no_mutation(n):
    game = Game(); game.start_round(n_players=n, tile_count=5)
    before = pickle.dumps(game)
    own = game.current_player_index
    for i, player in enumerate(game.players):
        if i != own:
            player.tiles = Hidden(player.tiles)
    game.stock = Hidden(game.stock); game.tiles = Hidden(game.tiles)
    agent = MonteCarloAgent(simulations=2, seed=7)
    agent.choose_action(game)
    for player in game.players:
        player.tiles = list(list.__iter__(player.tiles))
    game.stock = list(list.__iter__(game.stock)); game.tiles = list(list.__iter__(game.tiles))
    assert pickle.dumps(game) == before


@pytest.mark.parametrize("has_stock", [False, True])
def test_mc_clears_stats_on_draw_and_pass(has_stock):
    game = Game()
    game.players = [Player("IA", [Tile((1,1))]), Player("Outro", [Tile((6,3))])]
    game.table.add_first_tile(Tile((6,6)))
    game.has_stock = has_stock
    game.stock = [Tile((0,0))] if has_stock else []
    agent = MonteCarloAgent(seed=1)
    agent.last_stats = {"nodes": 999, "rollouts": 888}
    action = agent.choose_action(game)
    assert isinstance(action, DrawAction if has_stock else PassAction)
    assert agent.last_stats["nodes"] == agent.last_stats["rollouts"] == 0
    assert agent.last_stats["win_rate"] is None


def test_mc_fallback_respects_constraints(monkeypatch):
    game = Game(); game.players=[Player("IA",[Tile((6,6))]),Player("Outro",[Tile((1,1))])]
    agent = MonteCarloAgent(seed=1)
    monkeypatch.setattr(agent.rng, "shuffle", lambda pool: None)
    sample = agent._determinize_light_game(game,0,[(2,2),(1,3),(0,0)],{1:[(frozenset((2,)),0)]})
    assert all(2 not in tuple(tile) for tile in sample.players[1].tiles)


def test_mc_impossible_constraints_do_not_silently_accept_invalid_hand():
    game = Game(); game.players=[Player("IA",[Tile((6,6))]),Player("Outro",[Tile((1,1))])]
    with pytest.raises(SamplingLimit):
        MonteCarloAgent(seed=1)._determinize_light_game(game,0,[(2,2)],{1:[(frozenset((2,)),0)]})


def test_mc_unconstrained_samples_vary_and_reproduce_with_seed():
    game=Game()
    game.players=[Player("IA",[Tile((6,6))]),Player("Outro",[Tile((1,1)),Tile((2,2))])]
    game.has_stock=True;game.stock=[Tile((0,0)),Tile((0,1))]
    pool=[(a,b) for a in range(7) for b in range(a,7) if (a,b)!=(6,6)]
    original=pool.copy()
    def samples(agent):
        result=[]
        for _ in range(12):
            sample=agent._determinize_light_game(game,0,pool,{1:[]})
            hand=tuple(sorted(tuple(tile) for tile in sample.players[1].tiles))
            stock=tuple(tuple(tile) for tile in sample.stock)
            result.append((hand,stock))
        return result
    first=samples(MonteCarloAgent(seed=7))
    assert len({hand for hand,_ in first})>1
    assert len({stock for _,stock in first})>1
    assert samples(MonteCarloAgent(seed=7))==first
    assert pool==original


def test_mc_deadline_keeps_legal_action_and_no_false_win_rate():
    game=Game();game.start_round(n_players=4,tile_count=5)
    agent=MonteCarloAgent(seed=1,time_limit=1e-12)
    action=agent.choose_action(game)
    assert agent.last_stats["batches"] == 0
    assert agent.last_stats["win_rate"] is None
    game.apply_action(action)


@pytest.mark.parametrize("kwargs", [{"simulations":0},{"simulations":1.5},{"rollout_greedy_prob":1.1},{"time_limit":0}])
def test_mc_rejects_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        MonteCarloAgent(**kwargs)


@pytest.mark.parametrize("n", [2,3,4])
@pytest.mark.parametrize("stock", [False,True])
def test_mc_complete_rounds(n,stock):
    state=random.getstate();random.seed(100+n)
    try:
        game=Game();game.start_round(n_players=n,tile_count=5,has_stock=stock)
        agents=[MonteCarloAgent(simulations=2,seed=i) for i in range(n)]
        for _ in range(200):
            if game.round_over:break
            game.apply_action(agents[game.current_player_index].choose_action(game))
            tiles=[t for p in game.players for t in p.tiles]+game.stock+game.tiles+list(game.table.tiles_deque)
            assert len(tiles)==28
            assert len({tuple(sorted(t)) for t in tiles})==28
        assert game.round_over
    finally:random.setstate(state)


def test_entrypoint_terminal(monkeypatch):
    called=[]
    monkeypatch.setattr("builtins.input",lambda _:"2")
    monkeypatch.setattr(main,"run_cli",lambda:called.append("cli"))
    monkeypatch.setattr(main,"launch_gui",lambda:called.append("gui"))
    main.main();assert called==["cli"]


@pytest.mark.parametrize("answer",["","1"])
def test_entrypoint_graphical(monkeypatch,answer):
    called=[]
    monkeypatch.setattr("builtins.input",lambda _:answer)
    monkeypatch.setattr(main,"launch_gui",lambda:called.append("gui"))
    main.main();assert called==["gui"]


def test_cli_selects_monte_carlo(monkeypatch):
    monkeypatch.setattr("builtins.input",lambda _:"4")
    assert isinstance(CLI().ask_agent_type(4),MonteCarloAgent)


class Root:
    def __init__(self):self.callbacks={};self.cancelled=[]
    def after(self,delay,callback):
        key=str(len(self.callbacks)+1);self.callbacks[key]=callback;return key
    def after_cancel(self,key):self.cancelled.append(key);self.callbacks.pop(key,None)


def gui_stub():
    ui=object.__new__(DominoGUI)
    ui.root=Root();ui.game=Game();ui.game.start_round(n_players=2)
    ui.agents=[RandomAgent(),RandomAgent()];ui.paused=False;ui.after_id="pending"
    ui.poll_id=None;ui._ai_future=None;ui._generation=0
    ui.btn_pause=SimpleNamespace(config=lambda **kwargs:None)
    ui.turn_banner=SimpleNamespace(config=lambda **kwargs:None)
    ui.delay_ms=SimpleNamespace(get=lambda:50)
    ui._redraw=lambda:None;ui._on_round_over=lambda:None
    ui._extract_agent_metrics=lambda agent,action:(0,0,0.0,"test")
    ui._apply_and_record=lambda idx,player,action,*args:ui.game.apply_action(action)
    return ui


def test_gui_pause_cancels_callback_and_blocks_stale_execution():
    ui=gui_stub();ui._toggle_pause()
    assert "pending" in ui.root.cancelled
    ui._execute_ai_turn()
    assert ui.game.public_history==[]


def test_gui_pending_result_waits_for_resume():
    ui=gui_stub();ui.paused=True;ui.after_id=None
    f=Future();f.set_result((RandomAgent().choose_action(ui.game),1.0));ui._ai_future=f
    ui._poll_ai_turn(0,ui.game.current_player_index,False)
    assert ui.game.public_history==[]
    ui.paused=False
    ui._poll_ai_turn(0,ui.game.current_player_index,False)
    assert len(ui.game.public_history)==1


def test_gui_step_applies_only_one_pending_action_and_remains_paused():
    ui=gui_stub();ui.paused=True
    f=Future();f.set_result((RandomAgent().choose_action(ui.game),1.0));ui._ai_future=f
    ui._step_ai_once()
    assert len(ui.game.public_history)==1
    assert ui.paused and ui._ai_future is None


def test_gui_new_round_discards_old_result():
    ui=gui_stub();ui._ai_future=Future();ui.poll_id="poll"
    ui._cancel_ai_work();ui._poll_ai_turn(0,0,False)
    assert ui.game.public_history==[]
    assert ui._generation==1


def test_gui_human_cannot_reveal_opponents_even_if_checkbox_is_set():
    ui=gui_stub();ui.is_ai_vs_ai=False;ui.agents=[None,RandomAgent()]
    ui.reveal_all_var=SimpleNamespace(get=lambda:True)
    assert ui._can_reveal_hand(0)
    assert not ui._can_reveal_hand(1)
    ui.game.round_over=True
    assert ui._can_reveal_hand(1)


def test_gui_agent_factory_returns_independent_objects():
    first=create_agent("MonteCarloAgent");second=create_agent("MonteCarloAgent")
    assert first is not second and first.rng is not second.rng
