"""Create and run the Qt Widgets application."""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow

from desktop_book_player.ui import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Desktop Book Player")

    window = MainWindow()
    window.show()

    return app.exec()
