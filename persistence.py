from pathlib import Path
import json

ROOT_DIR = Path(__file__).parent
SAVE_DIR = ROOT_DIR / "saves"


def _ensure_save_dir() -> None:
    """Makes sure that the saves directory exists"""
    if not SAVE_DIR.exists():
        SAVE_DIR.mkdir(parents=True, exist_ok=True)


def get_save_list() -> list[str]:
    """Returns a list of available save file names (without .json)."""
    _ensure_save_dir()
    return [file.stem for file in SAVE_DIR.glob("*.json")]


def load_game(filename: str) -> dict:
    """Loads a game state dictionary from a JSON file."""

    cleaned_filename = clean_filename(filename)
    file_path = SAVE_DIR / f"{cleaned_filename}.json"
    try:
        with open(file_path, "r") as file:
            return json.load(file)
    except Exception as e:
        print(f"Failed to load game: {e}")
        return {}


def clean_filename(filename: str) -> str:
    """Removes all non-alphanumeric characters and converts to lowercase."""
    return "".join(c for c in filename if c.isalnum()).lower()


def save_game(filename: str, game_data: dict) -> bool:
    """Saves the game state dictionary to a JSON file."""

    _ensure_save_dir()
    cleaned_filename = clean_filename(filename)
    file_path = SAVE_DIR / f"{cleaned_filename}.json"
    try:
        with open(file_path, "w") as file:
            json.dump(game_data, file, indent=4)
            return True

    except Exception as e:
        print(f"Failed to save game: {e}")
        return False
