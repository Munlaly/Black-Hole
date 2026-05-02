from enum import Enum
from PySide6.QtCore import Signal, QObject


class Cell_Types(Enum):
    PLAYER1_SHIP = 0
    PLAYER2_SHIP = 1
    EMPTY = 3
    HOLE = 4


class Game_Phases(Enum):
    SETUP = 0
    IN_PROGRESS = 1
    FINISHED = 3


class Players(Enum):
    PLAYER1 = 0
    PLAYER2 = 1


class GameModel(QObject):

    shipMoved = Signal(int, int, int, int)  # start_r, start_c, end_r, end_c
    shipCaptured = Signal(int, int, int)  # player, row, col
    turnChanged = Signal(int)  # new_player
    gameOver = Signal(int)  # winner
    boardReset = Signal(int, list, int)  # size, grid, current_turn

    def __init__(self, size: int):
        super().__init__()

        self.__size: int = size
        self.__player_turn: Players = Players.PLAYER1
        self.__game_phase: Game_Phases = Game_Phases.SETUP

        self.p1_score: int = 0
        self.p2_score: int = 0

        self.generate_board()

    def __genCell(self, row: int, col: int) -> Cell_Types:
        """Generates the cell based on the position"""
        if row == self.__size // 2 and col == self.__size // 2:
            return Cell_Types.HOLE
        if (row == col or row + col == self.__size - 1) and row <= self.__size // 2:
            return Cell_Types.PLAYER1_SHIP
        if (row == col or row + col == self.__size - 1) and row > self.__size // 2:
            return Cell_Types.PLAYER2_SHIP
        else:
            return Cell_Types.EMPTY

    def generate_board(self):
        """Initializes the game board"""
        self.__board = [
            [self.__genCell(row, col) for col in range(self.__size)]
            for row in range(self.__size)
        ]

    def move_ship(self, start_pos: tuple[int, int], direction: tuple[int, int]) -> None:
        """Moves the ship"""
        if self.__game_phase != Game_Phases.IN_PROGRESS:
            return

        start_r, start_c = start_pos
        d_row, d_col = direction

        cell_val = self.__board[start_r][start_c]
        if (
            self.__player_turn == Players.PLAYER1
            and cell_val != Cell_Types.PLAYER1_SHIP
        ) or (
            self.__player_turn == Players.PLAYER2
            and cell_val != Cell_Types.PLAYER2_SHIP
        ):
            return

        curr_r, curr_c = start_r, start_c
        fell_in_hole = False
        while True:
            next_r = curr_r + d_row
            next_c = curr_c + d_col

            if not (0 <= next_r < self.__size and 0 <= next_c < self.__size):
                break

            next_cell = self.__board[next_r][next_c]

            if next_cell in (Cell_Types.PLAYER1_SHIP, Cell_Types.PLAYER2_SHIP):
                break

            curr_r, curr_c = next_r, next_c

            if next_cell == Cell_Types.HOLE:
                fell_in_hole = True
                break

        if curr_r == start_r and curr_c == start_c:
            return

        moving_ship = self.__board[start_r][start_c]
        self.__board[start_r][start_c] = Cell_Types.EMPTY

        if fell_in_hole:

            if self.__player_turn == Players.PLAYER1:
                self.p1_score += 1
            else:
                self.p2_score += 1

            self.shipCaptured.emit(self.__player_turn.value, curr_r, curr_c)

            win_target = (self.__size - 1) // 2
            if self.p1_score == win_target or self.p2_score == win_target:
                self.__game_phase = Game_Phases.FINISHED
                self.gameOver.emit(self.__player_turn.value)
                return
        else:
            self.__board[curr_r][curr_c] = moving_ship
            self.shipMoved.emit(start_r, start_c, curr_r, curr_c)

        if self.__player_turn == Players.PLAYER1:
            self.__player_turn = Players.PLAYER2
        else:
            self.__player_turn = Players.PLAYER1

        self.turnChanged.emit(self.__player_turn.value)
