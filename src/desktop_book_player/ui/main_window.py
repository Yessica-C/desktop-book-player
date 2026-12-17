from PySide6.QtWidgets import QMainWindow

from desktop_book_player.ui.views.homepage import Homepage

class MainWindow(QMainWindow):
    """The main window of the application."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Desktop Book Player")
        self.resize(1280, 720)
        self.setCentralWidget(Homepage(self))
