from concurrent.futures import Future
from types import SimpleNamespace
import tkinter as tk

import pytest

from agents import RandomAgent
from domino.game import Game
from domino.player import Player
from domino.tile import Tile
from interfaces.gui import DominoGUI


def configuration_ui(players=4, tiles="7"):
    ui = object.__new__(DominoGUI)
    ui.root = tk.Tcl()  # Variáveis reais do Tk, sem abrir uma janela.
    ui.cfg_n_players = tk.IntVar(master=ui.root, value=players)
    ui.cfg_tile_count = tk.StringVar(master=ui.root, value=tiles)
    ui.cfg_has_stock = tk.BooleanVar(master=ui.root, value=True)
    ui.cfg_pull_one = tk.BooleanVar(master=ui.root, value=False)
    ui.game = object()
    return ui


@pytest.mark.parametrize("tiles", ["", " ", "abc", "5.5", "5.0", "-1", "0", "4", "8", "29"])
def test_invalid_piece_input_shows_error_without_starting_or_replacing_game(monkeypatch, tiles):
    ui = configuration_ui(tiles=tiles)
    original = ui.game
    errors = []
    monkeypatch.setattr("interfaces.gui.messagebox.showerror", lambda *args: errors.append(args))
    ui._start_match_from_setup()
    assert ui.game is original
    assert len(errors) == 1
    assert errors[0][0] == "Configuração inválida"
    assert "inteiro" in errors[0][1] or "5 a 7" in errors[0][1]


@pytest.mark.parametrize("players,tiles", [(2,"5"),(2,"14"),(3,"9"),(4,"7"),(4," 5 ")])
def test_valid_piece_counts_are_parsed_as_integers(players, tiles):
    ui = configuration_ui(players, tiles)
    assert ui._read_match_configuration() == (players, int(tiles), True, False)


@pytest.mark.parametrize("tiles", ["", "abc", "5.5"])
def test_switching_players_while_piece_field_is_incomplete_keeps_form_usable(tiles):
    ui = configuration_ui(3, tiles)
    spin = {}
    refreshed = []
    ui.tile_spin = SimpleNamespace(config=lambda **kw: spin.update(kw))
    ui._refresh_agent_selectors = lambda: refreshed.append(True)
    ui._on_players_changed()
    assert spin["to"] == 9
    assert ui.cfg_tile_count.get() == tiles
    assert refreshed == [True]


def test_switching_players_clamps_valid_count_to_new_maximum():
    ui = configuration_ui(4, "14")
    ui.tile_spin = SimpleNamespace(config=lambda **kw: None)
    ui._refresh_agent_selectors = lambda: None
    ui._on_players_changed()
    assert ui.cfg_tile_count.get() == "7"


def test_invalid_new_round_does_not_discard_current_round(monkeypatch):
    ui = configuration_ui(tiles="")
    original = ui.game
    errors = []
    monkeypatch.setattr("interfaces.gui.messagebox.showerror", lambda *args: errors.append(args))
    ui._start_new_round()
    assert ui.game is original
    assert len(errors) == 1


def banner_ui():
    ui = object.__new__(DominoGUI)
    ui.game = Game()
    ui.game.players = [Player("P1", [Tile((1, 1))]), Player("P2", [Tile((2, 2))])]
    ui.game.current_player_index = 1
    ui.agents = [None, RandomAgent()]
    ui.paused = False
    ui.after_id = None
    ui.poll_id = None
    ui._ai_future = None
    ui._generation = 0
    ui.banner = {"text": "Sua vez (P1): selecione uma peça destacada."}
    ui.turn_banner = SimpleNamespace(config=lambda **kw: ui.banner.update(kw))
    ui.btn_pause = SimpleNamespace(config=lambda **kw: None)
    ui.delay_ms = SimpleNamespace(get=lambda: 50)
    ui.scheduled = []
    ui.cancelled = []
    ui.root = SimpleNamespace(
        after=lambda delay, callback: ui.scheduled.append(callback) or "pending",
        after_cancel=lambda token: ui.cancelled.append(token),
    )
    ui._redraw = lambda: None
    ui._on_round_over = lambda: None
    return ui


def test_scheduling_ai_replaces_old_human_banner():
    ui = banner_ui()
    ui._schedule_next_turn()
    assert ui.banner["text"] == "Vez de P2."
    assert ui.after_id == "pending"


def test_pause_and_resume_update_banner_and_pending_calculation():
    ui = banner_ui()
    ui._ai_future = Future()
    ui._toggle_pause()
    assert "IA pausada" in ui.banner["text"] and "P2" in ui.banner["text"]
    ui._toggle_pause()
    assert ui.banner["text"] == "P2 está calculando a jogada..."
    assert not ui.scheduled  # Não duplica o cálculo já em andamento.


@pytest.mark.parametrize("single_step", [False, True])
def test_starting_ai_calculation_updates_banner(single_step):
    ui = banner_ui()
    ui.paused = single_step
    calls = []
    ui._executor = SimpleNamespace(submit=lambda fn: calls.append(fn) or Future())
    ui._execute_ai_turn(single_step=single_step)
    assert len(calls) == 1
    assert ui.banner["text"] == (
        "Executando um passo de P2..." if single_step else "P2 está calculando a jogada..."
    )
    assert ui.game.public_history == []


def test_manual_step_returns_to_paused_banner_after_one_action():
    ui = banner_ui()
    ui.paused = True
    ui.game.players[0].tiles = [Tile((1, 2))]
    ui.game.players[1].tiles.append(Tile((2, 3)))
    future = Future()
    future.set_result((RandomAgent().choose_action(ui.game), 1.0))
    ui._ai_future = future
    ui._extract_agent_metrics = lambda *args: (0, 0, 0.0, "test")
    ui._apply_and_record = lambda idx, player, action, *args: ui.game.apply_action(action)
    ui._step_ai_once()
    assert len(ui.game.public_history) == 1
    assert ui.paused
    assert "IA pausada" in ui.banner["text"]
    assert "Sua vez" in ui.banner["text"]  # A ação passou o turno ao humano.
    assert not ui.scheduled


@pytest.mark.parametrize("stock,expected", [(False, "PASSAR VEZ"), (True, "MONTE")])
def test_human_banner_explains_draw_or_pass_and_pause(stock, expected):
    ui = banner_ui()
    ui.game.current_player_index = 0
    ui.game.table.add_first_tile(Tile((6, 6)))
    ui.game.has_stock = stock
    ui.game.stock = [Tile((0, 0))] if stock else []
    ui.paused = True
    ui._schedule_next_turn()
    assert expected in ui.banner["text"]
    assert "Sua vez" in ui.banner["text"] and "IA pausada" in ui.banner["text"]
    assert not ui.scheduled


def test_banner_keeps_round_result_when_pause_is_pressed_after_game_over():
    ui = banner_ui()
    ui.game.round_over = True
    ui.banner["text"] = "Vitória de P1 (bateu)!"
    ui._toggle_pause()
    assert ui.banner["text"] == "Vitória de P1 (bateu)!"
