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
    SAVE = 4


class MainWindow(
    QWidget,
):
    def __init__(self, model: GameModel, persistence: Persistent):
        super().__init__()
        self.__model = model
        self.__persistence = persistence
        self.__quit_after_save: bool = False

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
        self.__save_screen: SaveScreen = SaveScreen()

        # Layout
        self.__layout: QStackedLayout = QStackedLayout()
        self.setLayout(self.__layout)

        self.__layout.addWidget(self.__welcome_screen)
        self.__layout.addWidget(self.__setup_screen)
        self.__layout.addWidget(self.__load_screen)
        self.__layout.addWidget(self.__game_board)
        self.__layout.addWidget(self.__save_screen)

        self.__layout.setCurrentIndex(Screens.WELCOME.value)

        self.__connect_signals()

    def __connect_signals(self):
        """Connects the signals."""
        # Menu Signals
        self.__welcome_screen.newGameClicked.connect(self.__show_setup_screen)
        self.__welcome_screen.loadGameClicked.connect(self.__show_load_screen)

        self.__setup_screen.startGameClicked.connect(self.__start_new_game)
        self.__load_screen.loadGameClicked.connect(self.__load_game)

        self.__setup_screen.backClicked.connect(
            lambda: self.__layout.setCurrentIndex(Screens.WELCOME.value)
        )
        self.__load_screen.backClicked.connect(
            lambda: self.__layout.setCurrentIndex(Screens.WELCOME.value)
        )

        self.__game_board.saveGameClicked.connect(self.__show_save_screen)
        self.__game_board.mainMenuClicked.connect(self.__request_main_menu)

        self.__save_screen.cancelClicked.connect(self.__handle_save_cancel)
        self.__save_screen.saveConfirmed.connect(self.__execute_save)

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
            self.__request_main_menu()
        else:
            pass

    def __show_save_screen(self):
        """Triggered when the game needs to be saved"""
        self.__layout.setCurrentIndex(Screens.SAVE.value)

    def __execute_save(self, filename: str):
        """Takes the confirmed filename, serializes the model, and saves to saves directory."""
        game_data = self.__model.serialize()
        success = self.__persistence.save_game(filename, game_data)

        if success:
            QMessageBox.information(self, "Success", "Game saved successfully!")
            self.__layout.setCurrentIndex(Screens.GAME_BOARD.value)
            self.__model.mark_as_saved()

            # Route them based on why the user is saving
            if self.__quit_after_save:
                self.__layout.setCurrentIndex(Screens.WELCOME.value)
                self.__quit_after_save = False
            else:
                self.__layout.setCurrentIndex(Screens.GAME_BOARD.value)
        else:
            QMessageBox.critical(
                self, "Error", "An unexpected error occurred while saving."
            )

    def __handle_save_cancel(self):
        """Triggered if the user cancels out of the save screen."""
        self.__quit_after_save = False
        self.__layout.setCurrentIndex(Screens.GAME_BOARD.value)

    def __request_main_menu(self):
        """Triggered when user clicks Main Menu from the game board."""
        if not self.__model.is_saved:
            # The game has unsaved changes
            reply = QMessageBox.question(
                self,
                "Unsaved Changes",
                "You have unsaved changes. Do you want to save before leaving?",
                QMessageBox.StandardButton.Save
                | QMessageBox.StandardButton.Discard
                | QMessageBox.StandardButton.Cancel,
            )

            if reply == QMessageBox.StandardButton.Save:
                # Send user to the save screen
                self.__quit_after_save = True
                self.__show_save_screen()
            elif reply == QMessageBox.StandardButton.Discard:
                # Discard changes and send user to main menu
                self.__layout.setCurrentIndex(Screens.WELCOME.value)
            else:
                # User clicked Cancel, leave user on game board
                pass
        else:
            # The game is already saved, send user to main menu
            self.__layout.setCurrentIndex(Screens.WELCOME.value)


if __name__ == "__main__":

    class TestApp(MainWindow):
        def __init__(self):
            test_model = GameModel()
            test_persistence = JsonPersistence()
            super().__init__(model=test_model, persistence=test_persistence)

    run(TestApp)
