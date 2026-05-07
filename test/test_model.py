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

    return


def test_move_others_ship(mock_model: GameModel) -> None:
    """Try to move other player's ship"""

    # Try to move Player2's ship when it's Player1' turn
    assert mock_model.move_ship((4, 0), (-1, 0)) == False

    # Cell hasn't changed
    assert mock_model[4, 0] == Cell_Types.PLAYER2_SHIP

    # Player1 ship hasn't moved
    assert mock_model[0, 0] == Cell_Types.PLAYER1_SHIP

    # Turn hasn't been flipped
    assert mock_model.current_player == Players.PLAYER1.value

    # Flip the turn to test for Player2
    mock_model._GameModel__player_turn = Players.PLAYER2

    # Try to move Player2's ship when it's Player1' turn
    assert mock_model.move_ship((0, 0), (1, 0)) == False

    # Cell hasn't changed
    assert mock_model[0, 0] == Cell_Types.PLAYER1_SHIP

    # Player1 ship hasn't moved
    assert mock_model[4, 0] == Cell_Types.PLAYER2_SHIP

    # Turn hasn't been flipped
    assert mock_model.current_player == Players.PLAYER2.value

    return


def test_move_empty_cell(mock_model: GameModel) -> None:
    """Tests if the ship is moved correctly"""

    # Try to move empty cell
    assert mock_model.move_ship((0, 1), (1, 0)) == False

    # Turn didn't change
    assert mock_model.current_player == Players.PLAYER1.value

    return


def test_edge_collision(mock_model: GameModel) -> None:
    """Test that a ship stops at the edge"""

    # Move ship at (1,1) left
    assert mock_model.move_ship((1, 1), (0, -1)) == True

    # Ship arrived to left -> (1,0)
    assert mock_model[1, 0] == Cell_Types.PLAYER1_SHIP
    # Original cell is empty
    assert mock_model[1, 1] == Cell_Types.EMPTY
    # Turn is fliped
    assert mock_model.current_player == Players.PLAYER2.value

    return


def test_ship_collision(mock_model: GameModel) -> None:
    """Test that a ship stops right before hitting another ship"""

    # Move ship from (0,0) right
    # There is a ship at (0,4), so it should stop at (0,3)
    assert mock_model.move_ship((0, 0), (0, 1)) == True

    # Ship stped at (0, 3)
    assert mock_model[0, 3] == Cell_Types.PLAYER1_SHIP
    # the ship at (0, 4) remained untouched
    assert mock_model[0, 4] == Cell_Types.PLAYER1_SHIP
    # Original cell is empty
    assert mock_model[0, 0] == Cell_Types.EMPTY
    # Turn is fliped
    assert mock_model.current_player == Players.PLAYER2.value

    return


def test_black_hole_capture(mock_model: GameModel) -> None:
    """Test that sliding into the black hole removes the ship and updates score"""

    # Setup signal catcher
    captured_signals = []
    mock_model.shipCaptured.connect(
        lambda player, dest: captured_signals.append((player, dest))
    )

    # Player1 moves from (1,1) to (1,2)
    assert mock_model.move_ship((1, 1), (0, 1)) == True
    # Player2 moves from (3, 1) to (3, 0) just to waste a turn
    assert mock_model.move_ship((3, 1), (0, -1)) == True
    # Player1 moves from (1,2) to (2,2) the black hole
    assert mock_model.move_ship((1, 2), (1, 0)) == True

    # Original cell is empty
    assert mock_model[1, 2] == Cell_Types.EMPTY

    # Hole is still there
    assert mock_model[2, 2] == Cell_Types.HOLE

    # Signal was emmited correctly
    assert len(captured_signals) == 1
    assert captured_signals[0] == (Players.PLAYER1.value, (2, 2))

    return


def test_game_over_condition(mock_model: GameModel):
    """Test that the game ends when a player reaches the required score"""

    # Add 1 point to Payer1
    mock_model._GameModel__p1_score = 1

    # Setup signal catcher
    game_over_signals = []
    mock_model.gameOver.connect(lambda winner: game_over_signals.append(winner))

    # Player1 moves from (1,1) to (1,2)
    assert mock_model.move_ship((1, 1), (0, 1)) == True
    # Player2 moves from (3, 1) to (3, 0) just to waste a turn
    assert mock_model.move_ship((3, 1), (0, -1)) == True
    # Player1 moves from (1,2) to (2,2) the black hole
    assert mock_model.move_ship((1, 2), (1, 0)) == True

    # Game ended
    assert len(game_over_signals) == 1
    assert game_over_signals[0] == Players.PLAYER1.value

    # game_phase is set to FINISHED
    assert mock_model._GameModel__game_phase == Game_Phases.FINISHED

    return
