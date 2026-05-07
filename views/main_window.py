from PySide6.QtWidgets import QWidget, QStackedLayout, QDialog, QMessageBox
from PySide6.QtGui import QColor, QIcon, QPaintEvent, QPainter, QLinearGradient
from PySide6.QtCore import Signal, Qt

import sys
from pathlib import Path
from enum import Enum

sys.path.append(str(Path(__file__).parent.parent))

from run import run
from persistence import *
from model import Game_Phases, GameModel, Players
from menus import *
from game_board import GameBoard


class Screens(Enum):
    WELCOME = 0
    SETUP = 1
    LOAD = 2
    GAME_BOARD = 3


class MainWindow(
    QWidget,
):
    def __init__(self, model: GameModel, persistence: Persistent):
        super().__init__()
        self.__model = model
        self.__persistence = persistence

        # Set window Style
        self.setWindowTitle("Black Hole")
        self.setWindowIcon(
            QIcon(str(Path(__file__).parent.parent / "img" / "window_icon.png"))
        )

        # Screens
        self.__welcome_screen: WelcomeScreen = WelcomeScreen()
        self.__setup_screen: SetupScreen = SetupScreen()
        self.__load_screen: LoadScreen = LoadScreen()
        self.__game_board: GameBoard = GameBoard(model=self.__model)

        # Layout
        self.__layout: QStackedLayout = QStackedLayout()
        self.setLayout(self.__layout)

        self.__layout.addWidget(self.__welcome_screen)
        self.__layout.addWidget(self.__setup_screen)
        self.__layout.addWidget(self.__load_screen)
        self.__layout.addWidget(self.__game_board)

        self.__layout.setCurrentIndex(Screens.WELCOME.value)

        self.__connect_signals()

    def __connect_signals(self):
        """Connects the signals."""
        # Menu Signals
        self.__welcome_screen.newGameClicked.connect(self.__show_setup_screen)
        self.__welcome_screen.loadGameClicked.connect(self.__show_load_screen)

        self.__setup_screen.startGameClicked.connect(self.__start_new_game)
        self.__load_screen.loadGameClicked.connect(self.__load_game)

        # Model Signals
        self.__model.gameOver.connect(self.__handle_game_over)

    def __show_setup_screen(self):
        """Triggers when setup screen opens"""
        self.__layout.setCurrentIndex(Screens.SETUP.value)

    def __show_load_screen(self):
        """Triggers when load screen opens"""
        self.__load_screen.update_list()
        self.__layout.setCurrentIndex(Screens.LOAD.value)

    def __start_new_game(self, size: int, p1_name: str, p2_name: str):
        """Triggers when new game starts"""

        self.__model.new_game(size, p1_name, p2_name)

        self.__game_board.generate_board(p1_name, p2_name)

        self.__layout.setCurrentIndex(Screens.GAME_BOARD.value)

    def __load_game(self, filename: str):
        """Triggers when game is loading"""
        game_data = self.__persistence.load_game(filename)

        if game_data:
            success = self.__model.deserialize(game_data)

            if success:
                self.__game_board.generate_board(
                    self.__model.p1_name, self.__model.p2_name
                )
                self.__layout.setCurrentIndex(Screens.GAME_BOARD.value)
                return

        # If loading fails, show an error popup
        QMessageBox.critical(self, "Load Error", "Failed to load the save file.")

    def __handle_game_over(self, winner_value: int):
        """Triggered when the model emits the gameOver signal."""
        winner_name = (
            self.__model.p1_name
            if winner_value == Players.PLAYER1.value
            else self.__model.p2_name
        )

        # Show a popup message
        msg = QMessageBox(self)
        msg.setWindowTitle("Game Over!")
        msg.setText(f"{winner_name} won the game!")
        msg.setIcon(QMessageBox.Icon.Information)

        # Add custom buttons
        menu_btn = msg.addButton("Main Menu", QMessageBox.ButtonRole.AcceptRole)
        stay_btn = msg.addButton("View Board", QMessageBox.ButtonRole.RejectRole)

        msg.exec()

        clicked_button = msg.clickedButton()
        if msg.buttonRole(clicked_button) == QMessageBox.ButtonRole.AcceptRole:
            self.__layout.setCurrentIndex(Screens.WELCOME.value)
        else:
            pass


if __name__ == "__main__":

    class TestApp(MainWindow):
        def __init__(self):
            test_model = GameModel()
            test_persistence = JsonPersistence()
            super().__init__(model=test_model, persistence=test_persistence)

    run(TestApp)
