from PySide6.QtWidgets import (
    QWidget,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QFormLayout,
    QListWidget,
    QMessageBox,
    QHBoxLayout,
)

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPaintEvent, QPainter, QLinearGradient, QColor

# Remove later
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from run import run
from persistence import Persistent, JsonPersistence


class WelcomeScreen(QWidget):
    # Signals
    newGameClicked = Signal()
    loadGameClicked = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        # Create Widgets
        self.__title: QLabel = QLabel("Black Hole", self)
        self.__new_game_btn: QPushButton = QPushButton("New Game", self)
        self.__load_game_btn: QPushButton = QPushButton("Load Game", self)

        # Style widgets
        font = self.__title.font()
        font.setPointSize(48)
        font.setBold(True)

        palette = self.__title.palette()
        palette.setColor(self.__title.foregroundRole(), QColor("#ffffff"))
        self.__title.setPalette(palette)

        self.__title.setFont(font)
        self.__title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__title.setContentsMargins(0, 0, 0, 40)

        # Add widgets to layout
        self.__layout: QLayout = QVBoxLayout()
        self.__layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setLayout(self.__layout)
        self.__layout.addWidget(self.__title)
        self.__layout.addWidget(self.__new_game_btn)
        self.__layout.addWidget(self.__load_game_btn)

        # Connect signals
        self.__new_game_btn.clicked.connect(self.newGameClicked.emit)
        self.__load_game_btn.clicked.connect(self.loadGameClicked.emit)

    def paintEvent(self, event: QPaintEvent) -> None:
        """Fires whenever the window needs to be drawn."""
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), self.height())

        gradient.setColorAt(0.0, QColor("#0b0c10"))
        gradient.setColorAt(0.5, QColor("#000000"))
        gradient.setColorAt(1.0, QColor("#1f102a"))

        painter.fillRect(self.rect(), gradient)


class SetupScreen(QWidget):

    # Signal
    startGameClicked = Signal(int, str, str)
    backClicked = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        # Create Widgets
        self.__title: QLabel = QLabel("Game Setup", self)

        self.__p1_label: QLabel = QLabel("Player 1 Name:", self)
        self.__p1_input: QLineEdit = QLineEdit(self)
        self.__p1_input.setText("Player 1")

        self.__p2_label: QLabel = QLabel("Player 2 Name:", self)
        self.__p2_input: QLineEdit = QLineEdit(self)
        self.__p2_input.setText("Player 2")

        self.__size_label: QLabel = QLabel("Board Size", self)

        self.__size_input: QSpinBox = QSpinBox(self)
        self.__size_input.setMinimum(5)
        self.__size_input.setMaximum(9)
        self.__size_input.setSingleStep(2)

        self.__start_btn: QPushButton = QPushButton("Start Game", self)
        self.__back_btn: QPushButton = QPushButton("Back", self)

        # Style Widgets
        title_font = self.__title.font()
        title_font.setPointSize(36)
        title_font.setBold(True)
        self.__title.setFont(title_font)

        palette = self.__title.palette()
        palette.setColor(self.__title.foregroundRole(), QColor("#ffffff"))
        self.__title.setPalette(palette)
        self.__title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__title.setContentsMargins(0, 0, 0, 30)

        label_font = self.__p1_label.font()
        label_font.setPointSize(14)
        for label in [self.__p1_label, self.__p2_label, self.__size_label]:
            label.setPalette(palette)
            label.setFont(label_font)

        # Add widgets lo layout
        self.__layout: QVBoxLayout = QVBoxLayout()
        self.__layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.__form_layout: QFormLayout = QFormLayout()
        self.__form_layout.addRow(self.__p1_label, self.__p1_input)
        self.__form_layout.addRow(self.__p2_label, self.__p2_input)
        self.__form_layout.addRow(self.__size_label, self.__size_input)

        self.__btn_layout: QHBoxLayout = QHBoxLayout()
        self.__btn_layout.addWidget(self.__back_btn)
        self.__btn_layout.addWidget(self.__start_btn)

        self.__layout.addWidget(self.__title)
        self.__layout.addLayout(self.__form_layout)

        self.__layout.addSpacing(20)
        self.__layout.addLayout(self.__btn_layout)

        self.setLayout(self.__layout)

        # Connect Signals
        self.__start_btn.clicked.connect(self.__submit)
        self.__back_btn.clicked.connect(self.backClicked.emit)

    def __submit(self):
        """Reads the inputs and emits the signal."""
        size = self.__size_input.value()
        p1_name = self.__p1_input.text().strip()
        p2_name = self.__p2_input.text().strip()

        if not p1_name:
            p1_name = "Player 1"

        if not p2_name:
            p2_name = "Player 2"

        self.startGameClicked.emit(size, p1_name, p2_name)

    def paintEvent(self, event: QPaintEvent) -> None:
        """Fires whenever the window needs to be drawn."""
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), self.height())

        gradient.setColorAt(0.0, QColor("#0b0c10"))
        gradient.setColorAt(0.5, QColor("#000000"))
        gradient.setColorAt(1.0, QColor("#1f102a"))

        painter.fillRect(self.rect(), gradient)


class LoadScreen(QWidget):
    # Signal
    loadGameClicked = Signal(str)
    backClicked = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.__data_manager: Persistent = JsonPersistence()

        # Create Widgets
        self.__title: QLabel = QLabel("Select game to load!", self)
        self.__save_list: QListWidget = QListWidget(self)
        self.__back_btn: QPushButton = QPushButton("Back", self)
        self.__load_btn: QPushButton = QPushButton("Load Game", self)

        # Style Widgets
        title_font = self.__title.font()
        title_font.setPointSize(36)
        title_font.setBold(True)
        self.__title.setFont(title_font)

        palette = self.__title.palette()
        palette.setColor(self.__title.foregroundRole(), QColor("#ffffff"))
        self.__title.setPalette(palette)
        self.__title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__title.setContentsMargins(0, 0, 0, 30)

        self.__save_list.setPalette(palette)
        list_font = self.__save_list.font()
        list_font.setPointSize(14)
        self.__save_list.setFont(list_font)
        self.__save_list.setStyleSheet(
            "background-color: rgba(0, 0, 0, 100); border: 2px solid #45f3ff; border-radius: 10px; padding: 10px;"
        )

        # Add Widgets to layout
        self.__btn_layout: QHBoxLayout = QHBoxLayout()
        self.__btn_layout.addWidget(self.__back_btn)
        self.__btn_layout.addWidget(self.__load_btn)

        self.__layout: QLayout = QVBoxLayout()
        self.__layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.__layout.addWidget(self.__title)
        self.__layout.addWidget(self.__save_list)
        self.__layout.addSpacing(20)
        self.__layout.addLayout(self.__btn_layout)

        self.setLayout(self.__layout)

        # Connect signal
        self.__load_btn.clicked.connect(self.__load)
        self.__back_btn.clicked.connect(self.backClicked.emit)

    def update_list(self) -> None:
        """Updates the list of the save files by recreating the list."""
        self.__save_list.clear()
        saves = self.__data_manager.get_save_list()
        self.__save_list.addItems(saves)

    def __load(self):
        """Finds out which item is selected and emits the signal."""
        selected_items = self.__save_list.selectedItems()

        if len(selected_items) > 0:
            selected_game = selected_items[0].text()
            self.loadGameClicked.emit(selected_game)
        else:
            QMessageBox.warning(self, "Warning", "Please select a save file first!")

    def paintEvent(self, event: QPaintEvent) -> None:
        """Fires whenever the window needs to be drawn."""
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), self.height())

        gradient.setColorAt(0.0, QColor("#0b0c10"))
        gradient.setColorAt(0.5, QColor("#000000"))
        gradient.setColorAt(1.0, QColor("#1f102a"))

        painter.fillRect(self.rect(), gradient)


class SaveScreen(QWidget):
    # Signals
    saveConfirmed = Signal(str)
    cancelClicked = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.__data_manager = JsonPersistence()

        # Create Widgets
        self.__title = QLabel("Save Game", self)
        self.__name_label = QLabel("Enter Save Name:", self)
        self.__name_input = QLineEdit(self)

        self.__save_btn = QPushButton("Save", self)
        self.__cancel_btn = QPushButton("Cancel", self)

        # Style Widgets
        title_font = self.__title.font()
        title_font.setPointSize(36)
        title_font.setBold(True)
        self.__title.setFont(title_font)

        palette = self.__title.palette()
        palette.setColor(self.__title.foregroundRole(), QColor("#ffffff"))
        self.__title.setPalette(palette)
        self.__title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__title.setContentsMargins(0, 0, 0, 30)

        label_font = self.__name_label.font()
        label_font.setPointSize(14)
        self.__name_label.setFont(label_font)
        self.__name_label.setPalette(palette)

        # Layouts
        self.__layout = QVBoxLayout()
        self.__layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.__form_layout = QFormLayout()
        self.__form_layout.addRow(self.__name_label, self.__name_input)

        self.__btn_layout = QHBoxLayout()
        self.__btn_layout.addWidget(self.__cancel_btn)
        self.__btn_layout.addWidget(self.__save_btn)

        self.__layout.addWidget(self.__title)
        self.__layout.addLayout(self.__form_layout)
        self.__layout.addSpacing(20)
        self.__layout.addLayout(self.__btn_layout)

        self.setLayout(self.__layout)

        # Connect Signals
        self.__save_btn.clicked.connect(self.__attempt_save)
        self.__cancel_btn.clicked.connect(self.cancelClicked.emit)

    def __attempt_save(self):
        """Validates the input and checks for overwrites before emitting the signal."""
        filename = self.__name_input.text().strip()

        if not filename:
            QMessageBox.warning(self, "Warning", "Please enter a save name.")
            return

        # Clean the filename
        cleaned_name = self.__data_manager.clean_filename(filename)
        existing_saves = self.__data_manager.get_save_list()

        # Check for overwrite
        if cleaned_name in existing_saves:
            reply = QMessageBox.question(
                self,
                "Overwrite Save?",
                f"A save file named '{cleaned_name}' already exists. Do you want to overwrite it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )

            if reply == QMessageBox.StandardButton.No:
                return

        # If it's a new file or the user clicked clicked Yes, emit the signal
        self.saveConfirmed.emit(cleaned_name)

    def paintEvent(self, event: QPaintEvent) -> None:
        """Fires whenever the window needs to be drawn."""
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0.0, QColor("#0b0c10"))
        gradient.setColorAt(0.5, QColor("#000000"))
        gradient.setColorAt(1.0, QColor("#1f102a"))
        painter.fillRect(self.rect(), gradient)


if __name__ == "__main__":
    run(LoadScreen)
