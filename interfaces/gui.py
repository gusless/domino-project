from __future__ import annotations

import math
import random
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from time import perf_counter
import tkinter as tk
from tkinter import messagebox, ttk

from agents.base import BaseAgent
from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.monte_carlo_agent import MonteCarloAgent
from agents.random_agent import RandomAgent
from domino import rules
from domino.actions import Action, DrawAction, PassAction, PlayAction
from domino.game import Game
from domino.player import Player
from domino.table import Table
from domino.tile import Tile


AGENT_OPTIONS = [
    "Aleatório (Pool)",
    "RandomAgent",
    "GreedyAgent",
    "Minimax / Max-n",
    "MonteCarloAgent",
]


def create_agent(choice: str) -> BaseAgent:
    if choice == "Aleatório (Pool)":
        choice = random.choice(["RandomAgent", "GreedyAgent", "Minimax / Max-n", "MonteCarloAgent"])
    if choice == "RandomAgent":
        return RandomAgent()
    if choice == "GreedyAgent":
        return GreedyAgent()
    if choice == "Minimax / Max-n":
        return MinimaxAgent()
    if choice == "MonteCarloAgent":
        return MonteCarloAgent(simulations=25)
    raise ValueError(f"Agente desconhecido: {choice}")


class DominoGUI:
    """Interface gráfica de mesa quadrada para o jogo de dominó com métricas de IA."""

    # Paleta visual da mesa
    BG_OUTER = "#14211d"
    TABLE_FELT = "#1b4d3e"
    TABLE_BORDER = "#5c3a21"
    TILE_BG = "#fdfbf7"
    TILE_BACK = "#1e3a5f"
    TILE_BACK_ACCENT = "#3b6998"
    TILE_PLAYABLE = "#fff3b0"
    TILE_SELECTED = "#ffd166"
    PIP_COLOR = "#1a1a1a"
    PANEL_BG = "#101916"
    CARD_BG = "#1a2823"
    TEXT_LIGHT = "#f1f5f9"
    TEXT_MUTED = "#94a3b8"
    ACCENT = "#10b981"

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Dominó AI Arena — Mesa Quadrada & Métricas")
        self.root.geometry("1360x840")
        self.root.minsize(1180, 740)
        self.root.configure(bg=self.BG_OUTER)

        self.game = Game()
        self.agents: list[BaseAgent | None] = []
        self.agent_labels: list[str] = []
        self.is_ai_vs_ai: bool = False

        # Estado de interação humana
        self.selected_tile_idx: int | None = None
        self.tile_hitboxes: list[tuple[int, int, int, int, int]] = []
        self.side_hitboxes: list[tuple[int, int, int, int, str]] = []

        # Controle de tempo / agendamento IA vs IA
        self.delay_ms = tk.IntVar(value=800)
        self.reveal_all_var = tk.BooleanVar(value=False)
        self.paused = False
        self.after_id: str | None = None
        self.poll_id = None
        self._ai_future = None
        self._generation = 0
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="domino-ai")
        self.root.protocol("WM_DELETE_WINDOW", self._close)

        # Métricas por jogador
        self.metrics: list[dict] = []
        self.last_move_summary = "Aguardando início da partida..."

        # Variáveis de configuração (espelhando cli.py)
        self.cfg_n_players = tk.IntVar(value=4)
        self.cfg_tile_count = tk.StringVar(value="7")
        self.cfg_has_stock = tk.BooleanVar(value=True)
        self.cfg_pull_one = tk.BooleanVar(value=False)
        self.cfg_mode = tk.StringVar(value="ai_vs_ai")  # 'human' ou 'ai_vs_ai'
        self.cfg_global_agent = tk.StringVar(value="Minimax / Max-n")
        self.cfg_per_seat = tk.BooleanVar(value=False)
        self.cfg_seat_agents = [
            tk.StringVar(value="Minimax / Max-n"),
            tk.StringVar(value="MonteCarloAgent"),
            tk.StringVar(value="GreedyAgent"),
            tk.StringVar(value="RandomAgent"),
        ]

        self.container = tk.Frame(self.root, bg=self.BG_OUTER)
        self.container.pack(fill="both", expand=True)

        self._show_setup_screen()

    def run(self) -> None:
        self.root.mainloop()


    # TELA DE CONFIGURAÇÃO (ESPELHANDO A CLI + OPÇÕES DE SIMULAÇÃO)
    def _clear_container(self) -> None:
        self._cancel_ai_work()
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        for widget in self.container.winfo_children():
            widget.destroy()

    def _cancel_ai_work(self) -> None:
        self._generation += 1
        if self.poll_id is not None:
            self.root.after_cancel(self.poll_id)
            self.poll_id = None
        if self._ai_future is not None:
            self._ai_future.cancel()
            self._ai_future = None

    def _close(self) -> None:
        self._cancel_ai_work()
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
        self._executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()

    def _show_setup_screen(self) -> None:
        self._clear_container()

        wrapper = tk.Frame(self.container, bg=self.BG_OUTER)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(
            wrapper,
            bg=self.CARD_BG,
            padx=32,
            pady=26,
            highlightbackground="#2d443c",
            highlightthickness=1,
        )
        card.pack()

        tk.Label(
            card,
            text="DOMINÓ — CONFIGURAÇÃO DA PARTIDA",
            font=("Segoe UI", 16, "bold"),
            fg=self.ACCENT,
            bg=self.CARD_BG,
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            card,
            text="Mesmas regras e opções da CLI com visualização em mesa quadrada e métricas de IA.",
            font=("Segoe UI", 9),
            fg=self.TEXT_MUTED,
            bg=self.CARD_BG,
        ).pack(anchor="w", pady=(0, 18))

        grid = tk.Frame(card, bg=self.CARD_BG)
        grid.pack(fill="x")

        # quantidade de jogadores (2 a 4)
        tk.Label(grid, text="Quantidade de jogadores (2 a 4):", fg=self.TEXT_LIGHT, bg=self.CARD_BG, font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=6
        )
        players_frame = tk.Frame(grid, bg=self.CARD_BG)
        players_frame.grid(row=0, column=1, sticky="w", padx=(16, 0))
        for n in (2, 3, 4):
            tk.Radiobutton(
                players_frame,
                text=f"{n} Jogadores",
                variable=self.cfg_n_players,
                value=n,
                command=self._on_players_changed,
                bg=self.CARD_BG,
                fg=self.TEXT_LIGHT,
                selectcolor="#0f172a",
                activebackground=self.CARD_BG,
                activeforeground=self.ACCENT,
            ).pack(side="left", padx=(0, 10))

        # peças por jogador (mínimo 5)
        tk.Label(grid, text="Peças por jogador (mínimo 5):", fg=self.TEXT_LIGHT, bg=self.CARD_BG, font=("Segoe UI", 10)).grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.tile_spin = tk.Spinbox(
            grid,
            from_=5,
            to=7,
            textvariable=self.cfg_tile_count,
            width=6,
            font=("Segoe UI", 10),
        )
        self.tile_spin.grid(row=1, column=1, sticky="w", padx=(16, 0))

        # dorme / compra
        tk.Label(grid, text="Terá dorme / compra?", fg=self.TEXT_LIGHT, bg=self.CARD_BG, font=("Segoe UI", 10)).grid(
            row=2, column=0, sticky="w", pady=6
        )
        stock_frame = tk.Frame(grid, bg=self.CARD_BG)
        stock_frame.grid(row=2, column=1, sticky="w", padx=(16, 0))
        tk.Checkbutton(
            stock_frame,
            text="Sim (monte de compras)",
            variable=self.cfg_has_stock,
            bg=self.CARD_BG,
            fg=self.TEXT_LIGHT,
            selectcolor="#0f172a",
            activebackground=self.CARD_BG,
            activeforeground=self.ACCENT,
        ).pack(side="left")

        tk.Checkbutton(
            stock_frame,
            text="Comprar apenas 1 por vez (pull_one)",
            variable=self.cfg_pull_one,
            bg=self.CARD_BG,
            fg=self.TEXT_MUTED,
            selectcolor="#0f172a",
            activebackground=self.CARD_BG,
            activeforeground=self.ACCENT,
        ).pack(side="left", padx=(12, 0))

        # modo de jogo
        tk.Label(grid, text="Modo de Jogo:", fg=self.TEXT_LIGHT, bg=self.CARD_BG, font=("Segoe UI", 10)).grid(
            row=3, column=0, sticky="w", pady=6
        )
        mode_frame = tk.Frame(grid, bg=self.CARD_BG)
        mode_frame.grid(row=3, column=1, sticky="w", padx=(16, 0))
        tk.Radiobutton(
            mode_frame,
            text="Humano (P1) vs IAs",
            variable=self.cfg_mode,
            value="human",
            command=self._refresh_agent_selectors,
            bg=self.CARD_BG,
            fg=self.TEXT_LIGHT,
            selectcolor="#0f172a",
            activebackground=self.CARD_BG,
            activeforeground=self.ACCENT,
        ).pack(side="left", padx=(0, 12))
        tk.Radiobutton(
            mode_frame,
            text="IA vs IA (Todas as peças visíveis)",
            variable=self.cfg_mode,
            value="ai_vs_ai",
            command=self._refresh_agent_selectors,
            bg=self.CARD_BG,
            fg=self.TEXT_LIGHT,
            selectcolor="#0f172a",
            activebackground=self.CARD_BG,
            activeforeground=self.ACCENT,
        ).pack(side="left")

        # delay entre jogadas (IA vs IA)
        tk.Label(grid, text="Delay entre jogadas (IA):", fg=self.TEXT_LIGHT, bg=self.CARD_BG, font=("Segoe UI", 10)).grid(
            row=4, column=0, sticky="w", pady=6
        )
        delay_frame = tk.Frame(grid, bg=self.CARD_BG)
        delay_frame.grid(row=4, column=1, sticky="w", padx=(16, 0))
        tk.Scale(
            delay_frame,
            from_=50,
            to=2500,
            resolution=50,
            orient="horizontal",
            variable=self.delay_ms,
            length=220,
            bg=self.CARD_BG,
            fg=self.TEXT_LIGHT,
            highlightthickness=0,
            troughcolor="#0f172a",
        ).pack(side="left")
        tk.Label(delay_frame, text="ms", fg=self.TEXT_MUTED, bg=self.CARD_BG).pack(side="left", padx=6)

        ttk.Separator(card, orient="horizontal").pack(fill="x", pady=14)

        # seleção de Agentes
        agent_header = tk.Frame(card, bg=self.CARD_BG)
        agent_header.pack(fill="x", pady=(0, 8))
        tk.Label(
            agent_header,
            text="Estratégia dos Agentes:",
            font=("Segoe UI", 10, "bold"),
            fg=self.TEXT_LIGHT,
            bg=self.CARD_BG,
        ).pack(side="left")

        tk.Checkbutton(
            agent_header,
            text="Escolher agente individual por assento",
            variable=self.cfg_per_seat,
            command=self._refresh_agent_selectors,
            bg=self.CARD_BG,
            fg=self.ACCENT,
            selectcolor="#0f172a",
            activebackground=self.CARD_BG,
            activeforeground=self.ACCENT,
        ).pack(side="right")

        self.agent_selector_box = tk.Frame(card, bg=self.CARD_BG)
        self.agent_selector_box.pack(fill="x", pady=(0, 16))
        self._refresh_agent_selectors()

        tk.Button(
            card,
            text="INICIAR PARTIDA NA MESA",
            command=self._start_match_from_setup,
            bg=self.ACCENT,
            fg="#052e16",
            font=("Segoe UI", 11, "bold"),
            padx=20,
            pady=10,
            bd=0,
            cursor="hand2",
        ).pack(fill="x")

    def _on_players_changed(self) -> None:
        n = self.cfg_n_players.get()
        max_tiles = 28 // n
        self.tile_spin.config(to=max_tiles)
        try:
            tile_count = int(self.cfg_tile_count.get())
        except (ValueError, tk.TclError):
            # O campo pode estar vazio enquanto o usuário edita.
            pass
        else:
            if tile_count > max_tiles:
                self.cfg_tile_count.set(str(max_tiles))
        self._refresh_agent_selectors()

    def _refresh_agent_selectors(self) -> None:
        for w in self.agent_selector_box.winfo_children():
            w.destroy()

        n = self.cfg_n_players.get()
        is_ai = self.cfg_mode.get() == "ai_vs_ai"

        if not self.cfg_per_seat.get():
            row = tk.Frame(self.agent_selector_box, bg=self.CARD_BG)
            row.pack(fill="x", pady=4)
            tk.Label(
                row,
                text="Tipo de agente (padrão CLI):",
                fg=self.TEXT_LIGHT,
                bg=self.CARD_BG,
                width=26,
                anchor="w",
            ).pack(side="left")
            cb = ttk.Combobox(
                row,
                textvariable=self.cfg_global_agent,
                values=AGENT_OPTIONS,
                state="readonly",
                width=26,
            )
            cb.pack(side="left")
        else:
            seat_names = ["P1 (Sul)", "P2 (Oeste)", "P3 (Norte)", "P4 (Leste)"]
            if n == 2:
                seat_names = ["P1 (Sul)", "P2 (Norte)"]
            for i in range(n):
                row = tk.Frame(self.agent_selector_box, bg=self.CARD_BG)
                row.pack(fill="x", pady=3)
                tk.Label(
                    row,
                    text=f"{seat_names[i]}:",
                    fg=self.TEXT_LIGHT,
                    bg=self.CARD_BG,
                    width=26,
                    anchor="w",
                ).pack(side="left")
                if i == 0 and not is_ai:
                    tk.Label(
                        row,
                        text="Jogador Humano (Você)",
                        fg=self.ACCENT,
                        bg=self.CARD_BG,
                        font=("Segoe UI", 9, "bold"),
                    ).pack(side="left")
                else:
                    ttk.Combobox(
                        row,
                        textvariable=self.cfg_seat_agents[i],
                        values=AGENT_OPTIONS,
                        state="readonly",
                        width=26,
                    ).pack(side="left")

    def _read_match_configuration(self) -> tuple[int, int, bool, bool]:
        try:
            n_players = int(self.cfg_n_players.get())
            tile_count = int(self.cfg_tile_count.get())
        except (ValueError, TypeError, tk.TclError):
            raise ValueError("Informe um número inteiro de peças por jogador.") from None
        if not 2 <= n_players <= 4:
            raise ValueError("Só são permitidos de 2 a 4 jogadores.")
        if tile_count < 5 or tile_count * n_players > 28:
            raise ValueError(f"Para {n_players} jogadores, informe de 5 a {28 // n_players} peças por jogador.")
        return n_players, tile_count, self.cfg_has_stock.get(), self.cfg_pull_one.get()

    def _start_match_from_setup(self) -> None:
        try:
            n_players, _, _, _ = self._read_match_configuration()
        except ValueError as error:
            messagebox.showerror("Configuração inválida", str(error))
            return

        self.is_ai_vs_ai = self.cfg_mode.get() == "ai_vs_ai"
        self.reveal_all_var.set(self.is_ai_vs_ai)
        self.game = Game()
        self.agents = []
        self.agent_labels = []

        for i in range(n_players):
            if i == 0 and not self.is_ai_vs_ai:
                self.agents.append(None)
                self.agent_labels.append("Humano")
            else:
                choice = (
                    self.cfg_seat_agents[i].get()
                    if self.cfg_per_seat.get()
                    else self.cfg_global_agent.get()
                )
                agent = create_agent(choice)
                self.agents.append(agent)
                self.agent_labels.append(type(agent).__name__)

        self._build_game_screen()
        self._start_new_round()


    # TELA PRINCIPAL DO JOGO (MESA QUADRADA + PAINEL DE MÉTRICAS)
    def _build_game_screen(self) -> None:
        self._clear_container()

        # barra superior de controles
        topbar = tk.Frame(self.container, bg=self.PANEL_BG, height=48, padx=14, pady=8)
        topbar.pack(fill="x")

        tk.Button(
            topbar,
            text="← Configurações",
            command=self._show_setup_screen,
            bg="#263832",
            fg=self.TEXT_LIGHT,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left")

        tk.Button(
            topbar,
            text="Nova Rodada",
            command=self._start_new_round,
            bg=self.ACCENT,
            fg="#052e16",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2",
        ).pack(side="left", padx=(8, 16))

        self.btn_pause = tk.Button(
            topbar,
            text="Pausar IA",
            command=self._toggle_pause,
            bg="#334155",
            fg=self.TEXT_LIGHT,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
        )
        self.btn_pause.pack(side="left", padx=(0, 6))

        self.btn_step = tk.Button(
            topbar,
            text="Passo ⏭",
            command=self._step_ai_once,
            bg="#334155",
            fg=self.TEXT_LIGHT,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
        )
        self.btn_step.pack(side="left", padx=(0, 14))

        tk.Label(topbar, text="Delay IA:", fg=self.TEXT_MUTED, bg=self.PANEL_BG, font=("Segoe UI", 9)).pack(side="left")
        tk.Scale(
            topbar,
            from_=50,
            to=2500,
            resolution=50,
            orient="horizontal",
            variable=self.delay_ms,
            length=130,
            showvalue=True,
            bg=self.PANEL_BG,
            fg=self.TEXT_LIGHT,
            highlightthickness=0,
            troughcolor="#0f172a",
        ).pack(side="left", padx=(4, 14))

        self.reveal_check = tk.Checkbutton(
            topbar,
            text="Mostrar todas as peças",
            variable=self.reveal_all_var,
            command=self._redraw,
            bg=self.PANEL_BG,
            fg=self.TEXT_LIGHT,
            selectcolor="#0f172a",
            activebackground=self.PANEL_BG,
            activeforeground=self.ACCENT,
        )
        self.reveal_check.pack(side="left")
        if not self.is_ai_vs_ai:
            self.reveal_check.configure(state="disabled")

        self.turn_banner = tk.Label(
            topbar,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg="#fbbf24",
            bg=self.PANEL_BG,
        )
        self.turn_banner.pack(side="right")

        # area principal dividida: Mesa Quadrada (esquerda) + Métricas (direita)
        body = tk.Frame(self.container, bg=self.BG_OUTER)
        body.pack(fill="both", expand=True)

        # painel direito de métricas
        right_panel = tk.Frame(body, bg=self.PANEL_BG, width=410, padx=12, pady=10)
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)

        self._build_metrics_panel(right_panel)

        # canvas da mesa quadrada
        table_holder = tk.Frame(body, bg=self.BG_OUTER, padx=10, pady=10)
        table_holder.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(
            table_holder,
            bg=self.BG_OUTER,
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._redraw())
        self.canvas.bind("<Button-1>", self._on_canvas_click)

    def _build_metrics_panel(self, parent: tk.Frame) -> None:
        tk.Label(
            parent,
            text="MÉTRICAS DE QUALIDADE & PERFORMANCE",
            font=("Segoe UI", 10, "bold"),
            fg=self.ACCENT,
            bg=self.PANEL_BG,
        ).pack(anchor="w", pady=(0, 6))

        # status da última jogada
        status_box = tk.Frame(parent, bg=self.CARD_BG, padx=10, pady=8)
        status_box.pack(fill="x", pady=(0, 10))
        tk.Label(
            status_box,
            text="Última Ação / Telemetria:",
            font=("Segoe UI", 8, "bold"),
            fg=self.TEXT_MUTED,
            bg=self.CARD_BG,
        ).pack(anchor="w")
        self.lbl_last_move = tk.Label(
            status_box,
            text=self.last_move_summary,
            font=("Segoe UI", 9),
            fg=self.TEXT_LIGHT,
            bg=self.CARD_BG,
            justify="left",
            wraplength=365,
        )
        self.lbl_last_move.pack(anchor="w", pady=(2, 0))

        # cards individuais por jogador/agente
        self.player_metric_cards = tk.Frame(parent, bg=self.PANEL_BG)
        self.player_metric_cards.pack(fill="x", pady=(0, 10))

        # log de histórico da rodada
        tk.Label(
            parent,
            text="Histórico Visual de Jogadas & Busca:",
            font=("Segoe UI", 9, "bold"),
            fg=self.TEXT_MUTED,
            bg=self.PANEL_BG,
        ).pack(anchor="w", pady=(2, 4))

        log_frame = tk.Frame(parent, bg=self.CARD_BG, highlightbackground="#263832", highlightthickness=1)
        log_frame.pack(fill="both", expand=True)

        self.log_text = tk.Text(
            log_frame,
            bg="#0b1210",
            fg="#cbd5e1",
            font=("Consolas", 9),
            bd=0,
            padx=10,
            pady=8,
            wrap="word",
            state="disabled",
            spacing1=1,
            spacing3=2,
        )
        scroll = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log_text.pack(side="left", fill="both", expand=True)

        # estilos visuais (cores e pesos) para o log
        self.log_text.tag_configure("banner", foreground="#10b981", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("turn_num", foreground="#64748b", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("p0", foreground="#34d399", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("p1", foreground="#60a5fa", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("p2", foreground="#c084fc", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("p3", foreground="#fb923c", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("tile_badge", foreground="#fef08a", background="#1e293b", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("side_badge", foreground="#93c5fd", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("draw_badge", foreground="#22d3ee", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("pass_badge", foreground="#f87171", font=("Consolas", 9, "bold"))
        self.log_text.tag_configure("metric_key", foreground="#64748b", font=("Consolas", 8))
        self.log_text.tag_configure("metric_val", foreground="#e2e8f0", font=("Consolas", 8, "bold"))
        self.log_text.tag_configure("time_fast", foreground="#4ade80", font=("Consolas", 8, "bold"))
        self.log_text.tag_configure("time_slow", foreground="#fbbf24", font=("Consolas", 8, "bold"))
        self.log_text.tag_configure("sep", foreground="#1e293b", font=("Consolas", 8))
        self.log_text.tag_configure("win_banner", foreground="#fbbf24", font=("Consolas", 9, "bold"))

    def _append_segments(self, segments: list[tuple[str, str]]) -> None:
        """Insere múltiplos trechos estilizados no log."""
        self.log_text.configure(state="normal")
        for text, tag in segments:
            if tag:
                self.log_text.insert("end", text, tag)
            else:
                self.log_text.insert("end", text)
        self.log_text.insert("end", "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")


    def _reset_metrics(self) -> None:
        self.metrics = []
        for i in range(len(self.game.players)):
            self.metrics.append({
                "moves": 0,
                "total_time_ms": 0.0,
                "last_time_ms": 0.0,
                "total_nodes": 0,
                "last_nodes": 0,
                "total_cutoffs": 0,
                "last_cost_eval": 0.0,
                "points_played": 0,
                "strategy": "-",
            })

    def _start_new_round(self) -> None:
            try:
                n_players, tile_count, has_stock, pull_one = self._read_match_configuration()
            except ValueError as error:
                messagebox.showerror("Configuração inválida", str(error))
                return
            self._cancel_ai_work()
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None

            self.paused = False
            self.btn_pause.config(text="Pausar IA")
            self.turn_banner.config(text="Rodada em andamento.")
            self.selected_tile_idx = None

            self.game.start_round(
                n_players=n_players,
                tile_count=tile_count,
                has_stock=has_stock,
                pull_one=pull_one,
            )

            for i, p in enumerate(self.game.players):
                p.name = f"P{i + 1} ({self.agent_labels[i]})"

            self._reset_metrics()
            self.log_text.configure(state="normal")
            self.log_text.delete("1.0", "end")
            self.log_text.configure(state="disabled")

            starter_idx = self.game.current_player_index
            starter = self.game.current_player.name
            self.last_move_summary = f"Nova rodada iniciada! {starter} começa."

            self._append_segments([
                (f"◆ NOVA RODADA ({len(self.game.players)}P • {tile_count} peças)", "banner"),
            ])
            self._append_segments([
                ("  Quem começa: ", "metric_key"),
                (starter, f"p{starter_idx}"),
            ])
            self._append_segments([("─" * 44, "sep")])

            self._update_metrics_ui()
            self._redraw()
            self._schedule_next_turn()


    # EXECUÇÃO DOS TURNOS E COLETA DE MÉTRICAS
    def _toggle_pause(self) -> None:
        self.paused = not self.paused
        self.btn_pause.config(text="Retomar IA" if self.paused else "Pausar IA")
        if self.paused and self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        if not self.paused:
            self._schedule_next_turn()
        else:
            self._update_turn_banner()

    def _step_ai_once(self) -> None:
        if self.game.round_over:
            return
        idx = self.game.current_player_index
        if self.agents[idx] is not None:
            self.paused = True
            self.btn_pause.config(text="Retomar IA")
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            if self._ai_future is not None:
                if self.poll_id is not None:
                    self.root.after_cancel(self.poll_id)
                self._update_turn_banner(single_step=True)
                self._poll_ai_turn(self._generation, idx, True)
                return
            self._execute_ai_turn(single_step=True)

    def _schedule_next_turn(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        if self.game.round_over:
            self._on_round_over()
            return

        self._update_turn_banner()
        if self._ai_future is not None:
            return

        idx = self.game.current_player_index
        agent = self.agents[idx]

        if agent is None:
            # turno do Humano (P1)
            self._redraw()
            return

        if self.paused:
            return

        delay = max(30, int(self.delay_ms.get()))
        self.after_id = self.root.after(delay, self._execute_ai_turn)

    def _update_turn_banner(self, single_step: bool = False) -> None:
        if self.game.round_over:
            return  # Preserva o resultado mostrado por _on_round_over.
        idx = self.game.current_player_index
        name = f"P{idx + 1}"
        if self.agents[idx] is None:
            self._check_human_auto_options()
        elif single_step and self._ai_future is not None:
            self.turn_banner.config(text=f"Executando um passo de {name}...")
        elif self.paused:
            self.turn_banner.config(text=f"IA pausada — vez de {name}.")
        elif self._ai_future is not None:
            self.turn_banner.config(text=f"{name} está calculando a jogada...")
        else:
            self.turn_banner.config(text=f"Vez de {name}.")

    def _check_human_auto_options(self) -> None:
        """Se o humano não tem peças jogáveis, informa claramente na barra."""
        player = self.game.current_player
        playable = self.game.get_playable_indices(player)
        if not playable:
            if self.game.has_stock and self.game.stock:
                message = "Sua vez: sem encaixe — clique no MONTE para comprar!"
            else:
                message = "Sua vez: sem jogadas — clique em PASSAR VEZ!"
        else:
            message = "Sua vez (P1): selecione uma peça destacada."
        self.turn_banner.config(text=("IA pausada. " if self.paused else "") + message)

    def _execute_ai_turn(self, single_step: bool = False) -> None:
        self.after_id = None
        if self.game.round_over or (self.paused and not single_step) or self._ai_future is not None:
            return

        idx = self.game.current_player_index
        player = self.game.current_player
        agent = self.agents[idx]
        if agent is None:
            return

        snapshot = deepcopy(self.game)
        generation = self._generation
        def decide():
            t0 = perf_counter()
            action = agent.choose_action(snapshot)
            return action, (perf_counter() - t0) * 1000.0
        self._ai_future = self._executor.submit(decide)
        self._update_turn_banner(single_step=single_step)
        self.poll_id = self.root.after(20, lambda: self._poll_ai_turn(generation, idx, single_step))

    def _poll_ai_turn(self, generation: int, idx: int, single_step: bool) -> None:
        self.poll_id = None
        if generation != self._generation or self._ai_future is None:
            return
        if not self._ai_future.done() or (self.paused and not single_step):
            self.poll_id = self.root.after(20, lambda: self._poll_ai_turn(generation, idx, single_step))
            return
        future = self._ai_future
        self._ai_future = None
        try:
            action, elapsed_ms = future.result()
        except Exception as exc:
            self.paused = True
            self.btn_pause.config(text="Retomar IA")
            self._update_turn_banner()
            messagebox.showerror("Erro do agente", str(exc))
            return
        player = self.game.current_player
        agent = self.agents[idx]
        nodes, cutoffs, eval_cost, strategy_label = self._extract_agent_metrics(agent, action)

        self._apply_and_record(idx, player, action, elapsed_ms, nodes, cutoffs, eval_cost, strategy_label)

        if self.game.round_over:
            self._redraw()
            self._on_round_over()
        else:
            self._redraw()
            self._schedule_next_turn()

    def _extract_agent_metrics(
        self, agent: BaseAgent, action: Action
    ) -> tuple[int, int, float, str]:
        """Extrai nós expandidos, podas, custo/avaliação e estratégia do agente."""
        player = self.game.current_player

        if isinstance(agent, MinimaxAgent):
            stats = getattr(agent, "last_stats", {}) or {}
            nodes = int(stats.get("nodes", 0))
            cutoffs = int(stats.get("cutoffs", 0))
            samples = int(stats.get("samples", 0))
            strat = str(stats.get("strategy", "minimax"))
            # custo heurístico do estado atual sob perspectiva do agente
            eval_cost = float(player.get_tile_points())
            return nodes, cutoffs, eval_cost, f"{strat} ({samples} smp)"

        if isinstance(agent, MonteCarloAgent):
            rollouts = int(agent.last_stats.get("rollouts", 0))
            return rollouts, 0, float(player.get_tile_points()), f"MC ({agent.simulations} sim)"

        if isinstance(agent, GreedyAgent):
            playable = rules.get_playable_indices(player, self.game.table)
            tile_val = sum(player.tiles[action.tile_index]) if isinstance(action, PlayAction) else 0
            return len(playable), 0, float(tile_val), "Guloso (soma)"

        # RandomAgent
        playable = rules.get_playable_indices(player, self.game.table)
        return len(playable), 0, float(player.get_tile_points()), "Aleatório"

    def _apply_and_record(
        self,
        idx: int,
        player: Player,
        action: Action,
        elapsed_ms: float,
        nodes: int,
        cutoffs: int,
        eval_cost: float,
        strategy_label: str,
    ) -> None:
        m = self.metrics[idx]
        m["moves"] += 1
        m["total_time_ms"] += elapsed_ms
        m["last_time_ms"] = elapsed_ms
        m["total_nodes"] += nodes
        m["last_nodes"] = nodes
        m["total_cutoffs"] += cutoffs
        m["last_cost_eval"] = eval_cost
        m["strategy"] = strategy_label

        player_tag = f"p{idx}"
        turn_label = f"#{m['moves']:02d} "

        # linha 1 do log
        header_segments: list[tuple[str, str]] = [
            (turn_label, "turn_num"),
            (f"{player.name} ", player_tag),
        ]

        if isinstance(action, PlayAction):
            played_tile = player.tiles[action.tile_index]
            tile_pts = sum(played_tile)
            m["points_played"] += tile_pts
            side_pt = "Esq" if action.side == "left" else "Dir"
            desc = f"{player.name} jogou {played_tile} ({side_pt})"
            header_segments.extend([
                ("jogou ", ""),
                (f" {played_tile} ", "tile_badge"),
                (f" ➔ {side_pt}", "side_badge"),
            ])
        elif isinstance(action, DrawAction):
            desc = f"{player.name} comprou peça do monte"
            header_segments.append(("⬇ comprou do monte", "draw_badge"))
        else:
            desc = f"{player.name} passou a vez"
            header_segments.append(("⊘ passou a vez", "pass_badge"))

        try:
            self.game.apply_action(action)
        except Exception as exc:
            messagebox.showerror("Erro de Regra", str(exc))
            return

        self._append_segments(header_segments)

        # linha 2 do log
        hand_pts = player.get_tile_points()
        if self.agents[idx] is not None:
            agent_obj = self.agents[idx]
            if isinstance(agent_obj, MinimaxAgent):
                search_label = "Nós"
            elif isinstance(agent_obj, MonteCarloAgent):
                search_label = "Simul."
            else:
                search_label = "Opções"

            time_tag = "time_slow" if elapsed_ms >= 10.0 else "time_fast"
            metric_segments: list[tuple[str, str]] = [
                (f"    ↳ {search_label}: ", "metric_key"),
                (f"{nodes}", "metric_val"),
            ]
            if cutoffs > 0:
                metric_segments.extend([
                    (" | Podas: ", "metric_key"),
                    (f"{cutoffs}", "metric_val"),
                ])
            metric_segments.extend([
                (" | Mão: ", "metric_key"),
                (f"{hand_pts} pts" if self._can_reveal_hand(idx) else f"{len(player.tiles)} peças", "metric_val"),
                (" | Tempo: ", "metric_key"),
                (f"{elapsed_ms:.2f} ms", time_tag),
            ])
            self._append_segments(metric_segments)
            hand_label = f"{hand_pts} pts" if self._can_reveal_hand(idx) else f"{len(player.tiles)} peças"
            extra = f" | {search_label}: {nodes} | Mão: {hand_label} | {elapsed_ms:.2f} ms"
        else:
            self._append_segments([
                ("    ↳ Mão restante: ", "metric_key"),
                (f"{hand_pts} pts ({len(player.tiles)} peças)", "metric_val"),
            ])
            extra = f" | Mão: {hand_pts} pts"

        self._append_segments([("─" * 44, "sep")])

        self.last_move_summary = desc + extra
        self._update_metrics_ui()

    def _on_round_over(self) -> None:
        winner = self.game.winner
        if winner is None:
            title = "Rodada Trancada — Empate por pontos!"
        elif not winner.tiles:
            title = f"Vitória de {winner.name} (bateu)!"
        else:
            title = f"Vitória de {winner.name} (menor pontuação)!"

        self.turn_banner.config(text=title)
        self._append_segments([("═" * 44, "banner")])
        self._append_segments([(f"🏆 {title}", "win_banner")])
        for pos, p in enumerate(self.game.get_round_ranking(), start=1):
            p_idx = self.game.players.index(p)
            self._append_segments([
                (f"  {pos}º ", "turn_num"),
                (f"{p.name}: ", f"p{p_idx}"),
                (f"{p.get_tile_points()} pts", "metric_val"),
                (f" (Vitórias: {p.wins})", "metric_key"),
            ])
        self._append_segments([("═" * 44, "banner")])
        self._update_metrics_ui()


    def _update_metrics_ui(self) -> None:
        self.lbl_last_move.config(text=self.last_move_summary)

        for w in self.player_metric_cards.winfo_children():
            w.destroy()

        for i, p in enumerate(self.game.players):
            m = self.metrics[i]
            is_turn = (not self.game.round_over) and (i == self.game.current_player_index)
            border_color = "#fbbf24" if is_turn else "#263832"

            card = tk.Frame(
                self.player_metric_cards,
                bg=self.CARD_BG,
                padx=8,
                pady=6,
                highlightbackground=border_color,
                highlightthickness=2 if is_turn else 1,
            )
            card.pack(fill="x", pady=3)

            header = tk.Frame(card, bg=self.CARD_BG)
            header.pack(fill="x")
            tk.Label(
                header,
                text=f"{p.name}",
                font=("Segoe UI", 9, "bold"),
                fg="#fbbf24" if is_turn else self.TEXT_LIGHT,
                bg=self.CARD_BG,
            ).pack(side="left")
            tk.Label(
                header,
                text=(f"Vitórias: {p.wins} | Mão: {len(p.tiles)}"
                      + (f" ({p.get_tile_points()} pts)" if self._can_reveal_hand(i) else " peças")),
                font=("Segoe UI", 8, "bold"),
                fg=self.ACCENT,
                bg=self.CARD_BG,
            ).pack(side="right")

            if self.agents[i] is not None:
                avg_ms = (m["total_time_ms"] / m["moves"]) if m["moves"] else 0.0
                detail = (
                    f"Estratégia: {m['strategy']}  •  Podas: {m['total_cutoffs']}\n"
                    f"Nós/Sim: {m['last_nodes']} (Total: {m['total_nodes']})  •  "
                    f"Tempo: {m['last_time_ms']:.2f}ms (Méd: {avg_ms:.2f}ms)"
                )
            else:
                detail = f"Jogadas: {m['moves']}  •  Pontos descartados: {m['points_played']}"

            tk.Label(
                card,
                text=detail,
                font=("Consolas", 8),
                fg=self.TEXT_MUTED,
                bg=self.CARD_BG,
                justify="left",
            ).pack(anchor="w", pady=(2, 0))


    # INTERAÇÃO DO JOGADOR HUMANO NO CANVAS
    def _on_canvas_click(self, event: tk.Event) -> None:
        if self.game.round_over:
            return
        idx = self.game.current_player_index
        if self.agents[idx] is not None:
            return

        x, y = event.x, event.y

        # verifica clique nos botoes de açao da mesa 
        for x1, y1, x2, y2, action_tag in self.side_hitboxes:
            if x1 <= x <= x2 and y1 <= y <= y2:
                if action_tag == "draw":
                    self._human_apply(DrawAction())
                    return
                if action_tag == "pass":
                    self._human_apply(PassAction())
                    return
                if action_tag in ("left", "right") and self.selected_tile_idx is not None:
                    self._human_apply(PlayAction(self.selected_tile_idx, action_tag))
                    return

        # verifica clique em alguma peça da mão do P1
        player = self.game.current_player
        playable = self.game.get_playable_indices(player)

        for x1, y1, x2, y2, tile_idx in self.tile_hitboxes:
            if x1 <= x <= x2 and y1 <= y <= y2:
                if tile_idx not in playable:
                    return
                tile = player.tiles[tile_idx]
                if not self.game.table.tiles_deque:
                    self._human_apply(PlayAction(tile_idx, "right"))
                    return

                can_l = rules.can_place(tile, self.game.table, "left")
                can_r = rules.can_place(tile, self.game.table, "right")

                if can_l and not can_r:
                    self._human_apply(PlayAction(tile_idx, "left"))
                elif can_r and not can_l:
                    self._human_apply(PlayAction(tile_idx, "right"))
                elif can_l and can_r:
                    # permite escolher esquerda ou direita
                    self.selected_tile_idx = tile_idx
                    self._redraw()
                return

    def _human_apply(self, action: Action) -> None:
        self.selected_tile_idx = None
        player = self.game.current_player
        self._apply_and_record(0, player, action, 0.0, 0, 0, 0.0, "Humano")
        if self.game.round_over:
            self._redraw()
            self._on_round_over()
        else:
            self._redraw()
            self._schedule_next_turn()


    # RENDERIZAÇÃO DA MESA QUADRADA E PEÇAS DE DOMINÓ
    def _redraw(self) -> None:
        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")
        self.tile_hitboxes.clear()
        self.side_hitboxes.clear()

        w = max(640, self.canvas.winfo_width())
        h = max(600, self.canvas.winfo_height())

        # mesa quadrada centralizada com borda de madeira
        margin = 18
        side_len = min(w - 2 * margin, h - 2 * margin)
        tx1 = (w - side_len) / 2
        ty1 = (h - side_len) / 2
        tx2 = tx1 + side_len
        ty2 = ty1 + side_len

        # borda de madeira
        self.canvas.create_rectangle(
            tx1 - 10, ty1 - 10, tx2 + 10, ty2 + 10,
            fill=self.TABLE_BORDER, outline="#3b2313", width=3
        )
        # parte verde quadrada
        self.canvas.create_rectangle(
            tx1, ty1, tx2, ty2,
            fill=self.TABLE_FELT, outline="#0f2e24", width=2
        )

        # detalhes
        self.canvas.create_rectangle(
            tx1 + 115, ty1 + 115, tx2 - 115, ty2 - 115,
            outline="#246350", dash=(4, 4), width=1
        )

        if not self.game.players:
            return

        n_players = len(self.game.players)
        # Mapeamento dos assentos ao redor da mesa quadrada
        # 2 jogadores: Sul (0) e Norte (1)
        # 3 jogadores: Sul (0), Oeste (1), Norte (2)
        # 4 jogadores: Sul (0), Oeste (1), Norte (2), Leste (3)
        if n_players == 2:
            seat_positions = ["south", "north"]
        elif n_players == 3:
            seat_positions = ["south", "west", "north"]
        else:
            seat_positions = ["south", "west", "north", "east"]

        for idx, pos in enumerate(seat_positions):
            self._draw_player_seat(idx, pos, tx1, ty1, tx2, ty2)

        # desenha o dorme no canto superior esquerdo interno da mesa
        self._draw_stock_and_controls(tx1, ty1, tx2, ty2)

        # desenha a cadeia de peças jogadas no centro da mesa
        self._draw_board_chain(tx1 + 125, ty1 + 125, tx2 - 125, ty2 - 125)

    def _can_reveal_hand(self, player_idx: int) -> bool:
        return (self.game.round_over or self.agents[player_idx] is None
                or (self.is_ai_vs_ai and self.reveal_all_var.get()))

    def _draw_player_seat(
        self, player_idx: int, pos: str, tx1: float, ty1: float, tx2: float, ty2: float
    ) -> None:
        player = self.game.players[player_idx]
        is_turn = (not self.game.round_over) and (player_idx == self.game.current_player_index)
        is_human_seat = (player_idx == 0) and (self.agents[0] is None)
        show_faces = self._can_reveal_hand(player_idx)

        playable = (
            self.game.get_playable_indices(player)
            if (is_turn and is_human_seat)
            else []
        )

        cx = (tx1 + tx2) / 2
        cy = (ty1 + ty2) / 2

        tag_bg = "#fbbf24" if is_turn else "#0f2e24"
        tag_fg = "#0f172a" if is_turn else "#e2e8f0"
        label_txt = f"▶ {player.name}" if is_turn else player.name

        if pos == "south":
            self.canvas.create_rectangle(cx - 130, ty2 - 112, cx + 130, ty2 - 90, fill=tag_bg, outline="")
            self.canvas.create_text(cx, ty2 - 101, text=label_txt, fill=tag_fg, font=("Segoe UI", 9, "bold"))

            tw, th, gap = 38, 72, 6
            total_w = len(player.tiles) * (tw + gap) - gap
            start_x = cx - total_w / 2
            y = ty2 - 84

            for i, tile in enumerate(player.tiles):
                x = start_x + i * (tw + gap)
                is_play = i in playable
                is_sel = (i == self.selected_tile_idx) and is_human_seat
                offset_y = -8 if is_sel else (-4 if is_play else 0)
                self._draw_tile(
                    x, y + offset_y, tw, th, tile,
                    horizontal=False,
                    face_up=show_faces,
                    highlight=is_sel,
                    playable=is_play,
                )
                if is_human_seat:
                    self.tile_hitboxes.append((int(x), int(y + offset_y), int(x + tw), int(y + offset_y + th), i))

        elif pos == "north":
            self.canvas.create_rectangle(cx - 130, ty1 + 90, cx + 130, ty1 + 112, fill=tag_bg, outline="")
            self.canvas.create_text(cx, ty1 + 101, text=label_txt, fill=tag_fg, font=("Segoe UI", 9, "bold"))

            tw, th, gap = 34, 64, 5
            total_w = len(player.tiles) * (tw + gap) - gap
            start_x = cx - total_w / 2
            y = ty1 + 18

            for i, tile in enumerate(player.tiles):
                x = start_x + i * (tw + gap)
                self._draw_tile(x, y, tw, th, tile, horizontal=False, face_up=show_faces)

        elif pos == "west":
            self.canvas.create_rectangle(tx1 + 12, ty1 + 118, tx1 + 150, ty1 + 138, fill=tag_bg, outline="")
            self.canvas.create_text(tx1 + 81, ty1 + 128, text=label_txt, fill=tag_fg, font=("Segoe UI", 8, "bold"))

            tw, th, gap = 60, 30, 4
            total_h = len(player.tiles) * (th + gap) - gap
            start_y = cy - total_h / 2 + 12
            x = tx1 + 18

            for i, tile in enumerate(player.tiles):
                y = start_y + i * (th + gap)
                self._draw_tile(x, y, tw, th, tile, horizontal=True, face_up=show_faces)

        elif pos == "east":
            self.canvas.create_rectangle(tx2 - 150, ty1 + 118, tx2 - 12, ty1 + 138, fill=tag_bg, outline="")
            self.canvas.create_text(tx2 - 81, ty1 + 128, text=label_txt, fill=tag_fg, font=("Segoe UI", 8, "bold"))

            tw, th, gap = 60, 30, 4
            total_h = len(player.tiles) * (th + gap) - gap
            start_y = cy - total_h / 2 + 12
            x = tx2 - 18 - tw

            for i, tile in enumerate(player.tiles):
                y = start_y + i * (th + gap)
                self._draw_tile(x, y, tw, th, tile, horizontal=True, face_up=show_faces)

    def _draw_stock_and_controls(self, tx1: float, ty1: float, tx2: float, ty2: float) -> None:
        # caixa do dorme no canto superior esquerdo
        bx1, by1 = tx1 + 14, ty1 + 14
        bx2, by2 = bx1 + 118, by1 + 66
        stock_count = len(self.game.stock) if self.game.has_stock else 0

        is_human_turn = (
            not self.game.round_over
            and self.game.current_player_index == 0
            and self.agents[0] is None
        )
        human_playable = self.game.get_playable_indices(self.game.players[0]) if is_human_turn else []
        can_draw = is_human_turn and (not human_playable) and self.game.has_stock and stock_count > 0
        can_pass = is_human_turn and (not human_playable) and (not can_draw)

        self.canvas.create_rectangle(
            bx1, by1, bx2, by2,
            fill="#0f2e24" if not can_draw else "#d97706",
            outline="#fbbf24" if can_draw else "#3b6998",
            width=2,
        )
        self.canvas.create_text(
            (bx1 + bx2) / 2, by1 + 22,
            text=f"MONTE: {stock_count}" if self.game.has_stock else "SEM DORME",
            fill="#ffffff",
            font=("Segoe UI", 9, "bold"),
        )
        if can_draw:
            self.canvas.create_text(
                (bx1 + bx2) / 2, by1 + 45,
                text="[ CLIQUE P/ COMPRAR ]",
                fill="#fef08a",
                font=("Segoe UI", 8, "bold"),
            )
            self.side_hitboxes.append((int(bx1), int(by1), int(bx2), int(by2), "draw"))
        elif can_pass:
            self.canvas.create_rectangle(bx1, by2 + 6, bx2, by2 + 34, fill="#dc2626", outline="#fca5a5", width=2)
            self.canvas.create_text(
                (bx1 + bx2) / 2, by2 + 20,
                text="PASSAR VEZ",
                fill="#ffffff",
                font=("Segoe UI", 9, "bold"),
            )
            self.side_hitboxes.append((int(bx1), int(by2 + 6), int(bx2), int(by2 + 34), "pass"))

        # botões esquerda / direita quando peça pode jogar em ambos os lados
        if is_human_turn and self.selected_tile_idx is not None:
            cx = (tx1 + tx2) / 2
            by = ty2 - 150
            self.canvas.create_rectangle(cx - 145, by, cx - 10, by + 30, fill="#2563eb", outline="#93c5fd", width=2)
            self.canvas.create_text(cx - 77, by + 15, text="⬅ JOGAR ESQUERDA", fill="#ffffff", font=("Segoe UI", 8, "bold"))
            self.side_hitboxes.append((int(cx - 145), int(by), int(cx - 10), int(by + 30), "left"))

            self.canvas.create_rectangle(cx + 10, by, cx + 145, by + 30, fill="#2563eb", outline="#93c5fd", width=2)
            self.canvas.create_text(cx + 77, by + 15, text="JOGAR DIREITA ➡", fill="#ffffff", font=("Segoe UI", 8, "bold"))
            self.side_hitboxes.append((int(cx + 10), int(by), int(cx + 145), int(by + 30), "right"))

    def _draw_board_chain(self, x1: float, y1: float, x2: float, y2: float) -> None:
        tiles = list(self.game.table.tiles_deque)
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        if not tiles:
            self.canvas.create_text(
                cx, cy,
                text="MESA VAZIA\nAguardando primeira peça...",
                fill="#86efac",
                font=("Segoe UI", 11, "italic"),
                justify="center",
            )
            return

        left_end, right_end = self.game.table.get_sides()
        self.canvas.create_text(
            cx, y1 + 10,
            text=f"Ponta Esquerda: [{left_end}]   •   Peças na mesa: {len(tiles)}   •   Ponta Direita: [{right_end}]",
            fill="#d1fae5",
            font=("Segoe UI", 9, "bold"),
        )

        L = 46          # comprimento da peça
        S = 24          # largura da peça (e espessura da dobra)
        gap = 2         # pequeno espaçamento entre peças
        limit_left = x1 + 14
        limit_right = x2 - 14

        placements: list[tuple[float, float, float, float, Tile, bool]] = []

        cur_x = limit_left
        cur_y = y1 + 36
        direction = 1       
        turning = False     

        for t in tiles:
            if turning:
                w, h = S, L
                if direction == 1:
                    px = cur_x - w
                else:
                    px = cur_x

                placements.append((px, cur_y, w, h, t, False))

                cur_y = cur_y + h + gap
                direction *= -1
                if direction == -1:
                    cur_x = px + w
                else:
                    cur_x = px
                turning = False
                continue

            #carroça fica em pé, comum fica deitada
            w = S if t.is_double else L
            h = L if t.is_double else S

            if direction == 1:
                px = cur_x
                py = cur_y + (L - h) / 2
                disp = t
                next_x = px + w + gap
                hit_edge = (next_x + L > limit_right)
            else:
                px = cur_x - w
                py = cur_y + (L - h) / 2
                disp = Tile((t.right_side, t.left_side)) if not t.is_double else t
                next_x = px - gap
                hit_edge = (next_x - L < limit_left)

            placements.append((px, py, w, h, disp, not t.is_double))

            if hit_edge:
                cur_x = (px + w) if direction == 1 else px
                cur_y = cur_y + L + gap
                turning = True
            else:
                cur_x = next_x

        min_y = min(p[1] for p in placements)
        max_y = max(p[1] + p[3] for p in placements)
        shift_y = (cy + 12) - (min_y + max_y) / 2

        for px, py, w, h, disp, horiz in placements:
            self._draw_tile(px, py + shift_y, w, h, disp, horizontal=horiz, face_up=True)

    def _draw_tile(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        tile: Tile,
        horizontal: bool,
        face_up: bool,
        highlight: bool = False,
        playable: bool = False,
    ) -> None:
        if not face_up:
            self.canvas.create_rectangle(
                x, y, x + w, y + h,
                fill=self.TILE_BACK, outline="#0f172a", width=1.5
            )
            self.canvas.create_rectangle(
                x + 3, y + 3, x + w - 3, y + h - 3,
                outline=self.TILE_BACK_ACCENT, width=1
            )
            return

        bg = self.TILE_SELECTED if highlight else (self.TILE_PLAYABLE if playable else self.TILE_BG)
        border = "#d97706" if (highlight or playable) else "#334155"
        bw = 2 if (highlight or playable) else 1.2

        self.canvas.create_rectangle(x, y, x + w, y + h, fill=bg, outline=border, width=bw)

        if horizontal:
            mid_x = x + w / 2
            self.canvas.create_line(mid_x, y + 3, mid_x, y + h - 3, fill="#64748b", width=1.2)
            self._draw_pips(x, y, w / 2, h, tile.left_side)
            self._draw_pips(mid_x, y, w / 2, h, tile.right_side)
        else:
            mid_y = y + h / 2
            self.canvas.create_line(x + 3, mid_y, x + w - 3, mid_y, fill="#64748b", width=1.2)
            self._draw_pips(x, y, w, h / 2, tile.left_side)
            self._draw_pips(x, mid_y, w, h / 2, tile.right_side)

    def _draw_pips(self, x: float, y: float, w: float, h: float, value: int) -> None:
        """Desenha as bolinhas clássicas do dominó (0 a 6) proporcionalmente."""
        r = max(1.8, min(w, h) * 0.11)
        cx, cy = x + w / 2, y + h / 2
        dx, dy = w * 0.27, h * 0.27

        coords_map = {
            0: [],
            1: [(cx, cy)],
            2: [(cx - dx, cy - dy), (cx + dx, cy + dy)],
            3: [(cx - dx, cy - dy), (cx, cy), (cx + dx, cy + dy)],
            4: [(cx - dx, cy - dy), (cx + dx, cy - dy), (cx - dx, cy + dy), (cx + dx, cy + dy)],
            5: [(cx - dx, cy - dy), (cx + dx, cy - dy), (cx, cy), (cx - dx, cy + dy), (cx + dx, cy + dy)],
            6: [
                (cx - dx, cy - dy), (cx + dx, cy - dy),
                (cx - dx, cy),      (cx + dx, cy),
                (cx - dx, cy + dy), (cx + dx, cy + dy),
            ],
        }

        for px, py in coords_map.get(value, []):
            self.canvas.create_oval(px - r, py - r, px + r, py + r, fill=self.PIP_COLOR, outline="")


def launch_gui() -> None:
    app = DominoGUI()
    app.run()
