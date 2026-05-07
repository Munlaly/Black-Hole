from abc import ABC, abstractmethod
from pathlib import Path
import json


class Persistent(ABC):
    @abstractmethod
    def save_game(self, filename: str, game_data: dict) -> bool:
        pass

    @abstractmethod
    def load_game(self, filename: str) -> dict:
        pass

    @abstractmethod
    def get_save_list(self) -> list[str]:
        pass


class JsonPersistence(Persistent):
    """JSON implementation of the Persistent abstract base class."""

    def __init__(self):
        self.root_dir = Path(__file__).parent
        self.save_dir = self.root_dir / "saves"

    def _ensure_save_dir(self) -> None:
        """Makes sure that the saves directory exists."""
        if not self.save_dir.exists():
            self.save_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def clean_filename(filename: str) -> str:
        """Removes all non-alphanumeric characters and converts to lowercase."""
        return "".join(c for c in filename if c.isalnum()).lower()

    def get_save_list(self) -> list[str]:
        """Returns a list of available save file names (without .json)."""
        self._ensure_save_dir()
        return [file.stem for file in self.save_dir.glob("*.json")]

    def save_game(self, filename: str, game_data: dict) -> bool:
        """Saves the game state dictionary to a JSON file."""
        self._ensure_save_dir()
        cleaned_filename = self.clean_filename(filename)
        file_path = self.save_dir / f"{cleaned_filename}.json"

        try:
            with open(file_path, "w") as file:
                json.dump(game_data, file, indent=4)
                return True
        except Exception as e:
            print(f"Failed to save game: {e}")
            return False

    def load_game(self, filename: str) -> dict:
        """Loads a game state dictionary from a JSON file."""
        cleaned_filename = self.clean_filename(filename)
        file_path = self.save_dir / f"{cleaned_filename}.json"

        try:
            with open(file_path, "r") as file:
                return json.load(file)
        except Exception as e:
            print(f"Failed to load game: {e}")
            return {}
