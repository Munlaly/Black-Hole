import pytest
from pathlib import Path

from model import GameModel, Game_Phases, Players, Cell_Types
from test_model import test_initialization
import persistence


@pytest.fixture(autouse=True)
def mock_save_dir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(persistence, "SAVE_DIR", tmp_path)


@pytest.fixture
def mock_model() -> GameModel:
    model: GameModel = GameModel()
    model.new_game(5)
    return model


def test_model_serialize(mock_model: GameModel) -> None:
    """Test that the state is correctly serialized"""

    serialized_state = mock_model.serialize()

    # size is 5
    assert serialized_state["size"] == 5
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

    serialized_state = mock_model.serialize()

    loaded_model = GameModel()
    # Deserialize didn't fail
    success = loaded_model.deserialize(serialized_state)
    assert success is True

    test_initialization(loaded_model)
    return


# Test peristance.py
def test_clean_filename() -> None:
    """Tests that the filename cleaner strips symbols and lowers the string."""
    assert persistence.clean_filename("My_Save_01!") == "mysave01"
    assert persistence.clean_filename("  Hello/World?  ") == "helloworld"
    assert persistence.clean_filename("Valid123") == "valid123"
    return


def test_save_and_load_game() -> None:
    """Tests saving a dictionary to disk and loading it back."""
    dummy_data = {"size": 5, "player_turn": 1, "score": 100}

    # Test saving
    save_success = persistence.save_game("test_save", dummy_data)
    assert save_success is True

    # Test Loading
    loaded_data = persistence.load_game("test_save")
    assert loaded_data is not None
    assert loaded_data == dummy_data
    return


def test_load_nonexistent_game() -> None:
    """Tests that loading a file that doesn't exist safely returns None."""
    result = persistence.load_game("nonexistent_save")
    assert result is None
    return


def test_get_save_list() -> None:
    """Tests that the system correctly reads the saves directory."""
    # Should be empty first
    assert persistence.get_save_list() == []

    # Create three dummy saves
    persistence.save_game("save_a", {"data": 1})
    persistence.save_game("save_b", {"data": 2})
    persistence.save_game("save_c", {"data": 3})

    # Check that all save files are in the list
    saves = persistence.get_save_list()
    assert len(saves) == 3
    assert "savea" in saves
    assert "saveb" in saves
    assert "savec" in saves
    return
