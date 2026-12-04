from domino.game import Game
from interfaces.cli import CLI
from interfaces.gui import launch_gui
from controllers import *
from agents import *


def run_cli() -> None:
    cli = CLI()
    game = Game()

    n_players, tile_count, has_stock, pull_one = cli.ask_configuration()
    agent_type = type(cli.ask_agent_type(n_players))

    controllers: list[Controller]
    if cli.ask_agent_vs_agent():
        controllers = [AgentController(agent_type()) for _ in range(n_players)]
    else:
        controllers = [
            HumanController(cli),
            *(AgentController(agent_type()) for _ in range(n_players - 1))
        ]

    while True:
        game.start_round(
            n_players=n_players,
            tile_count=tile_count,
            has_stock=has_stock,
            pull_one=pull_one,
        )
        cli.play_round(game, controllers)
        if not cli.ask_yes_no("\nDeseja jogar outra rodada? (s/n): "):
            break


def main() -> None:
    choice = input("Escolha a interface — (1) Gráfica [padrão] ou (2) Terminal: ").strip()
    if choice == "2":
        run_cli()
    else:
        launch_gui()


if __name__ == "__main__":
    main()