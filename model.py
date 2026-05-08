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

    shipMoved = Signal(tuple, tuple)  # (start_r, start_c), (end_r, end_c)
    shipCaptured = Signal(int, tuple)  # player, (row, col)
    turnChanged = Signal(int)  # new_player
    gameOver = Signal(int)  # winner
    boardReset = Signal(int, list, int)  # size, grid, current_turn

    def __init__(
        self,
    ):
        super().__init__()
        self.__game_phase = Game_Phases.SETUP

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

    def __generate_board(self):
        """Initializes the game board"""
        self.__board = [
            [self.__genCell(row, col) for col in range(self.__size)]
            for row in range(self.__size)
        ]

    def move_ship(self, start_pos: tuple[int, int], direction: tuple[int, int]) -> bool:
        """Moves the ship"""
        if self.__game_phase != Game_Phases.IN_PROGRESS:
            return False

        start_r, start_c = start_pos
        d_row, d_col = direction

        # Check if player matches with his ship type
        cell_val = self.__board[start_r][start_c]
        if (
            self.__player_turn == Players.PLAYER1
            and cell_val != Cell_Types.PLAYER1_SHIP
        ) or (
            self.__player_turn == Players.PLAYER2
            and cell_val != Cell_Types.PLAYER2_SHIP
        ):
            return False

        # Moved the ship to the selected direction until possible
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
            return False

        # Update ship position and send shipMoved signal to View
        moving_ship = self.__board[start_r][start_c]
        self.__board[start_r][start_c] = Cell_Types.EMPTY

        if not fell_in_hole:
            self.__board[curr_r][curr_c] = moving_ship

        self.shipMoved.emit(start_pos, (curr_r, curr_c))

        self.__evaluate_move(fell_in_hole, (curr_r, curr_c))

        return True

    def __evaluate_move(self, fell_in_hole: bool, destination: tuple[int, int]) -> None:
        """Updates the player scores, checks for winner and flips turn"""
        self.__is_saved = False
        if fell_in_hole:
            if self.__player_turn == Players.PLAYER1:
                self.__p1_score += 1
            else:
                self.__p2_score += 1

            self.shipCaptured.emit(self.__player_turn.value, destination)

            # Check if the current player has won
            if (
                self.__p1_score >= self.__size // 2
                or self.__p2_score >= self.__size // 2
            ):
                self.__game_phase = Game_Phases.FINISHED
                self.gameOver.emit(self.__player_turn.value)
                return

        # Flip turns
        self.__player_turn = Players(self.__player_turn.value ^ 1)
        self.turnChanged.emit(self.__player_turn.value)

    def new_game(
        self, size: int, p1_name: str = "Player 1", p2_name: str = "Player 2"
    ) -> None:
        """Initializes a new game"""
        self.__size: int = size
        self.__p1_name: str = p1_name
        self.__p2_name: str = p2_name
        self.__player_turn: Players = Players.PLAYER1
        self.__game_phase: Game_Phases = Game_Phases.IN_PROGRESS
        self.__p1_score: int = 0
        self.__p2_score: int = 0
        self.__is_saved: bool = True

        self.__generate_board()
        self.boardReset.emit(size, self.__board, self.__player_turn.value)

    def serialize(self) -> dict:
        """Serialzies the game state into a dict"""
        return {
            "size": self.__size,
            "p1_name": self.__p1_name,
            "p2_name": self.__p2_name,
            "player_turn": self.__player_turn.value,
            "game_phase": self.__game_phase.value,
            "p1_score": self.__p1_score,
            "p2_score": self.__p2_score,
            "board": [[cell.value for cell in row] for row in self.__board],
        }

    def deserialize(self, game_data: dict) -> bool:
        """Constructs the game state from a dict"""
        try:
            self.__size = game_data["size"]
            self.__p1_name = game_data.get("p1_name", "Player 1")
            self.__p2_name = game_data.get("p2_name", "Player 2")
            self.__player_turn = Players(game_data["player_turn"])
            self.__game_phase = Game_Phases(game_data["game_phase"])
            self.__p1_score = game_data["p1_score"]
            self.__p2_score = game_data["p2_score"]

            self.__board = [
                [Cell_Types(cell) for cell in row] for row in game_data["board"]
            ]

            self.boardReset.emit(self.__size, self.__board, self.__player_turn.value)

            self.__is_saved = True
            return True

        except KeyError as e:
            print(f"Save file is corrupted. Missing key: {e}")
            return False
        except ValueError as e:
            print(f"Save file contains invalid Enum data: {e}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred while loading: {e}")
            return False

    def mark_as_saved(self) -> None:
        """Called by the Controller after successfully saving to disk."""
        self.__is_saved = True

    @property
    def size(self) -> int:
        return self.__size

    @property
    def current_player(self) -> int:
        return self.__player_turn.value

    @property
    def p1_name(self) -> str:
        return self.__p1_name

    @property
    def p2_name(self) -> str:
        return self.__p2_name

    @property
    def p1_score(self) -> int:
        return self.__p1_score

    @property
    def p2_score(self) -> int:
        return self.__p2_score

    def __getitem__(self, key: tuple[int, int]) -> Cell_Types:
        row, col = key
        return self.__board[row][col]

    @property
    def is_saved(self) -> bool:
        return self.__is_saved
