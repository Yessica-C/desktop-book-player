import PySide6
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from PySide6.QtCore import Qt, qVersion

from desktop_book_player.ui.widgets.library_entry import LibraryEntry


class Homepage(QWidget):
    def __init__(self, master=None, **kwargs):
        super().__init__(master)
        layout = QVBoxLayout(self)
        layout.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter
        )
        layout.setSpacing(4)  # Use 0 for no gap between widgets
        layout.addWidget(QLabel("Hello, World! - Homepage", self))        
        layout.addWidget(QLabel("Pyside Version: " + PySide6.__version__, self))

        self.library_entry = QWidget(self)
        self.library_entry_ui = LibraryEntry()
        self.library_entry_ui.setupUi(self.library_entry)
        layout.addWidget(self.library_entry)
