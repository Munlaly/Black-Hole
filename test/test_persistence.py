import pytest
from pathlib import Path

from model import GameModel, Game_Phases, Players, Cell_Types
import persistence


@pytest.fixture
def mock_model() -> GameModel:
    model: GameModel = GameModel()
    model.new_game(5, "Alice", "Bob")
    return model


@pytest.fixture
def json_persistence(tmp_path: Path) -> persistence.JsonPersistence:
    """Creates a JsonPersistence instance and points its save directory to a temporary test path."""
    p = persistence.JsonPersistence()
    p.save_dir = tmp_path
    return p


def test_model_serialize(mock_model: GameModel) -> None:
    """Test that the state is correctly serialized"""

    serialized_state = mock_model.serialize()

    # size is 5
    assert serialized_state["size"] == 5
    # Player1 is Alice
    assert serialized_state["p1_name"] == "Alice"
    # Player2 is Bob
    assert serialized_state["p2_name"] == "Bob"
    # It's Player1's turn
    assert serialized_state["player_turn"] == Players.PLAYER1.value
    # Game phase is IN_PROGRESS
    assert serialized_state["game_phase"] == Game_Phases.IN_PROGRESS.value
    # p1_score is 0
    assert serialized_state["p1_score"] == 0
    # p2_score is 0
    assert serialized_state["p2_score"] == 0

    # verify board
    for row in range(serialized_state["size"]):
        for col in range(serialized_state["size"]):
            # Check if black hole is in the middle
            if row == col and row == serialized_state["size"] // 2:
                assert serialized_state["board"][row][col] == Cell_Types.HOLE.value

            # Check Player1_Ship is in the right cell
            elif (
                row == col or row + col == serialized_state["size"] - 1
            ) and row <= serialized_state["size"] // 2:
                assert (
                    serialized_state["board"][row][col] == Cell_Types.PLAYER1_SHIP.value
                )

            # Check Player2_Ship is in the right cell
            elif (
                row == col or row + col == serialized_state["size"] - 1
            ) and row > serialized_state["size"] // 2:
                assert (
                    serialized_state["board"][row][col] == Cell_Types.PLAYER2_SHIP.value
                )

            # Check if the rest of the cells is empty
            else:
                assert serialized_state["board"][row][col] == Cell_Types.EMPTY.value

    return


def test_model_deserialize(mock_model: GameModel) -> None:
    """Test that the state is correctly deserialized from the dict"""

    #  Mutate the model so it is NOT in the default starting state
    # Player 1's ship is moved from (1, 1) to the left (1, 0)
    mock_model.move_ship((1, 1), (0, -1))

    mock_model._GameModel__p1_score = 4

    # Serialize this custom state
    serialized_state = mock_model.serialize()

    # Create a blank model and load the state
    loaded_model = GameModel()
    success = loaded_model.deserialize(serialized_state)

    # Load was successfull
    assert success is True

    #  Verify the states match exactly
    assert loaded_model.size == mock_model.size
    assert loaded_model.p1_name == "Alice"
    assert loaded_model.p2_name == "Bob"
    assert loaded_model.current_player == mock_model.current_player
    assert loaded_model.p1_score == mock_model.p1_score
    assert loaded_model.p2_score == mock_model.p2_score

    return


# Test persistence.py
def test_clean_filename() -> None:
    """Tests that the filename cleaner strips symbols and lowers the string."""
    assert persistence.JsonPersistence.clean_filename("My_Save_01!") == "mysave01"
    assert (
        persistence.JsonPersistence.clean_filename("  Hello/World?  ") == "helloworld"
    )
    assert persistence.JsonPersistence.clean_filename("Valid123") == "valid123"
    return


def test_save_and_load_game(json_persistence: persistence.JsonPersistence) -> None:
    """Tests saving a dictionary to disk and loading it back."""
    dummy_data = {"size": 5, "player_turn": 1, "score": 100}

    # Test saving
    save_success = json_persistence.save_game("test_save", dummy_data)
    assert save_success is True

    # Test Loading
    loaded_data = json_persistence.load_game("test_save")
    assert loaded_data is not None
    assert loaded_data == dummy_data
    return


def test_load_nonexistent_game(json_persistence: persistence.JsonPersistence) -> None:
    """Tests that loading a file that doesn't exist safely returns an empty dict."""
    result = json_persistence.load_game("nonexistent_save")

    assert result == {}
    return


def test_get_save_list(json_persistence: persistence.JsonPersistence) -> None:
    """Tests that the system correctly reads the saves directory."""
    # Should be empty first
    assert json_persistence.get_save_list() == []

    # Create three dummy saves
    json_persistence.save_game("save_a", {"data": 1})
    json_persistence.save_game("save_b", {"data": 2})
    json_persistence.save_game("save_c", {"data": 3})

    # Check that all save files are in the list
    saves = json_persistence.get_save_list()
    assert len(saves) == 3
    assert "savea" in saves
    assert "saveb" in saves
    assert "savec" in saves
    return
