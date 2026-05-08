from PySide6.QtWidgets import (
    QWidget,
    QGridLayout,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QLayout,
    QMessageBox,
)

from PySide6.QtCore import SIGNAL, Qt, QSize, Signal
from PySide6.QtGui import QPalette, QColor, QIcon

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

ROOT_DIR = Path(__file__).parent.parent
IMG_DIR = ROOT_DIR / "img"

from run import run

from model import Cell_Types, GameModel, Players


class GameBoard(QWidget):
    # Signals
    saveGameClicked = Signal()
    mainMenuClicked = Signal()

    def __init__(self, model: GameModel, parent: QWidget | None = None):
        super().__init__(parent)

        self.__model = model
        self.__selected_cell: tuple[int, int] | None = None
        self.__buttons: list[list[QPushButton]] = []

        self.__p1_name = "Player 1"
        self.__p2_name = "Player 2"

        self.__layout: QLayout = QVBoxLayout()
        self.__layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Header
        self.__header_layout = QHBoxLayout()

        self.__p1_score_label = QLabel()
        self.__turn_label = QLabel()
        self.__p2_score_label = QLabel()
        self.__save_btn = QPushButton("Save Game")
        self.__menu_btn = QPushButton("Main Menu")

        # Style Header
        header_font = self.__turn_label.font()
        header_font.setPointSize(18)
        header_font.setBold(True)

        for label in [self.__p1_score_label, self.__turn_label, self.__p2_score_label]:
            label.setFont(header_font)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            palette = label.palette()
            palette.setColor(label.foregroundRole(), QColor("#ffffff"))
            label.setPalette(palette)

        # Add widgets to header
        self.__header_layout.addWidget(self.__menu_btn)
        self.__header_layout.addStretch()
        self.__header_layout.addWidget(self.__p1_score_label)
        self.__header_layout.addWidget(self.__turn_label)
        self.__header_layout.addWidget(self.__p2_score_label)
        self.__header_layout.addStretch()
        self.__header_layout.addWidget(self.__save_btn)

        # Grid
        self.__grid_layout = QGridLayout()
        self.__grid_layout.setSpacing(5)

        self.__grid_wrapper = QHBoxLayout()
        self.__grid_wrapper.addStretch()
        self.__grid_wrapper.addLayout(self.__grid_layout)
        self.__grid_wrapper.addStretch()

        # Add layouts
        self.setLayout(self.__layout)
        self.__layout.addLayout(self.__header_layout)
        self.__layout.addSpacing(30)
        self.__layout.addLayout(self.__grid_wrapper)

        # Connect buttons to signals
        self.__save_btn.clicked.connect(self.saveGameClicked.emit)
        self.__menu_btn.clicked.connect(self.mainMenuClicked.emit)

    def __clear_grid(self):
        """Removes Everything from the grid."""
        while self.__grid_layout.count():
            item = self.__grid_layout.takeAt(0)
            if item:
                widget = item.widget()
                if widget:
                    widget.deleteLater()
        self.__buttons = []

    def __calculate_direction(
        self, start: tuple[int, int], target: tuple[int, int]
    ) -> tuple[int, int]:
        """Translates a start and target coordinate into a normalized direction vector."""
        start_r, start_c = start
        target_r, target_c = target

        d_row = target_r - start_r
        d_col = target_c - start_c

        # Treat diagonal move as deselect
        if d_row != 0 and d_col != 0:
            return (0, 0)

        # Normalize the vector to -1, 0, or 1
        norm_row = 0 if d_row == 0 else d_row // abs(d_row)
        norm_col = 0 if d_col == 0 else d_col // abs(d_col)

        return (norm_row, norm_col)

    def __on_cell_clicked(self, row: int, col: int):
        """Handles the click logic"""
        if self.__selected_cell is None:

            # Ignore clicks on cells which are not the player's ship
            cell_value: Cell_Types = self.__model[row, col]
            current_player: int = self.__model.current_player

            if (
                current_player == Players.PLAYER1.value
                and cell_value != Cell_Types.PLAYER1_SHIP
            ):
                return

            if (
                current_player == Players.PLAYER2.value
                and cell_value != Cell_Types.PLAYER2_SHIP
            ):
                return

            # First click: Select the ship
            self.__selected_cell = (row, col)
            self.__buttons[row][col].setStyleSheet("border: 3px solid yellow;")

        else:
            # Second click: Calculate and Attempt Move
            start_pos = self.__selected_cell
            target_pos = (row, col)

            direction = self.__calculate_direction(start_pos, target_pos)

            # Case 1: The user clicked the exact same cell
            if direction == (0, 0):
                self.__selected_cell = None

                self.__buttons[start_pos[0]][start_pos[1]].setStyleSheet(
                    "background-color: rgba(255, 255, 255, 0.05);"
                    "border: 1px solid #45f3ff;"
                    "border-radius: 5px;"
                )
                return

            # Case 2: The user clicked a different cell
            move_successful = self.__model.move_ship(start_pos, direction)

            if move_successful:
                self.__selected_cell = None
                self.update_view()
            else:
                QMessageBox.information(
                    self, "Invalid Move", "That move is not allowed."
                )
                self.__selected_cell = None
                self.__buttons[start_pos[0]][start_pos[1]].setStyleSheet(
                    "background-color: rgba(255, 255, 255, 0.05);"
                    "border: 1px solid #45f3ff;"
                    "border-radius: 5px;"
                )

    def update_view(self):
        """Reads the Model and colors the buttons accordingly."""
        size = self.__model.size

        # Update header
        current_player_name = (
            self.__p1_name
            if self.__model.current_player == Players.PLAYER1.value
            else self.__p2_name
        )

        self.__turn_label.setText(f"{current_player_name}'s Turn")
        self.__p1_score_label.setText(f"{self.__p1_name}: {self.__model.p1_score}")
        self.__p2_score_label.setText(f"{self.__p2_name}: {self.__model.p2_score}")

        # Iterate over the buttons and set them
        for row in range(size):
            for col in range(size):
                cell_value = self.__model[row, col]
                btn = self.__buttons[row][col]

                # Reset style to basic
                btn.setStyleSheet(
                    "background-color: rgba(255, 255, 255, 0.05);"
                    "border: 1px solid #45f3ff;"
                    "border-radius: 5px;"
                )

                # Add the right image to the cell
                if cell_value == Cell_Types.PLAYER1_SHIP:
                    icon_path = str(IMG_DIR / "player1_ship.svg")
                    btn.setIcon(QIcon(icon_path))
                    btn.setIconSize(QSize(45, 45))

                elif cell_value == Cell_Types.PLAYER2_SHIP:
                    icon_path = str(IMG_DIR / "player2_ship.svg")
                    btn.setIcon(QIcon(icon_path))
                    btn.setIconSize(QSize(45, 45))

                elif cell_value == Cell_Types.HOLE:
                    icon_path = str(IMG_DIR / "hole.svg")
                    btn.setIcon(QIcon(icon_path))
                    btn.setIconSize(QSize(50, 50))

                else:
                    btn.setIcon(QIcon())

    def generate_board(self, p1_name: str, p2_name: str):
        """Called by the MainWindow right before showing this screen."""
        # Update the header
        self.__p1_score_label.setText(f"{p1_name}: 0")
        self.__p2_score_label.setText(f"{p2_name}: 0")
        self.__turn_label.setText(f"{p1_name}'s Turn")
        self.__p1_name = p1_name
        self.__p2_name = p2_name

        self.__clear_grid()

        # Fill the grid with buttons

        size = self.__model.size
        self.__buttons = []

        for row in range(size):
            button_row = []
            for col in range(size):
                btn = QPushButton()
                btn.setFixedSize(60, 60)

                btn.clicked.connect(
                    lambda checked=False, r=row, c=col: self.__on_cell_clicked(r, c)
                )

                self.__grid_layout.addWidget(btn, row, col)
                button_row.append(btn)

            self.__buttons.append(button_row)

        self.update_view()


if __name__ == "__main__":

    class TestBoard(GameBoard):
        def __init__(self):
            test_model = GameModel()
            test_model.new_game(7)

            super().__init__(model=test_model)

            self.generate_board(p1_name="Alice", p2_name="Bob")

    run(TestBoard)
