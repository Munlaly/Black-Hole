from PySide6.QtWidgets import (
    QWidget,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QLabel,
    QLayout,
)

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPaintEvent, QPainter, QLinearGradient, QColor

# Remove later
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from run import run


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


if __name__ == "__main__":
    run(WelcomeScreen)
