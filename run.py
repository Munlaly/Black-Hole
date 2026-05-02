from PySide6.QtWidgets import QApplication, QWidget
import sys
from typing import NoReturn


def run(t: type[QWidget], *args, **kwargs) -> NoReturn:
    a = QApplication()
    w = t(*args, **kwargs)
    w.show()
    sys.exit(a.exec())
