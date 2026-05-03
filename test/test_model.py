import pytest

from model import GameModel, Players, Game_Phases, Cell_Types


@pytest.fixture
def mock_model() -> GameModel:
    model: GameModel = GameModel()
    model.new_game(5)
    return model


def test_initialization(mock_model: GameModel) -> None:
    """Test that a new game initializes the board, turn, phase, and size correctly"""

    # Check size (5)
    assert mock_model.size == 5

    # Check if it's Player1's turn
    assert mock_model.current_player == Players.PLAYER1.value

    # Check game phase
    assert mock_model._GameModel__game_phase == Game_Phases.IN_PROGRESS

    # Chech board
    for row in range(mock_model.size):
        for col in range(mock_model.size):
            # Check if black hole is in the middle
            if row == col and row == mock_model.size // 2:
                assert mock_model[row, col] == Cell_Types.HOLE

            # Check Player1_Ship is in the right cell
            elif (
                row == col or row + col == mock_model.size - 1
            ) and row <= mock_model.size // 2:
                assert mock_model[row, col] == Cell_Types.PLAYER1_SHIP

            # Check Player2_Ship is in the right cell
            elif (
                row == col or row + col == mock_model.size - 1
            ) and row > mock_model.size // 2:
                assert mock_model[row, col] == Cell_Types.PLAYER2_SHIP

            # Check if the rest of the cells is empty
            else:
                assert mock_model[row, col] == Cell_Types.EMPTY
