from pathlib import Path

import PySide6
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from PySide6.QtCore import Qt, qVersion

from desktop_book_player.ui.components.library_panel_component import LibraryPanelComponent


class Homepage(QWidget):
	def __init__(self, master=None, **kwargs):
		super().__init__(master)
		layout = QVBoxLayout(self)
		layout.setSpacing(4)  # Use 0 for no gap between widgets

		library = LibraryPanelComponent()
		self.library_panel = library
		cover_path = Path(__file__).resolve().parents[2] / "assets" / "images" / "no_cover.jpg"
		library.add_entry("Book Title 1", "Author 1", "1:23:45", cover_path)
		library.add_entry("Book Title 2", "Author 2", "2:34:56", cover_path)
		library.add_entry("Book Title 3", "Author 3", "3:45:67", cover_path)
		library.add_entry("Book Title 4", "Author 4", "4:56:78", cover_path)
		library.add_entry("Book Title 5", "Author 5", "5:67:89", cover_path)
		library.add_entry("Book Title 6", "Author 6", "6:78:90", cover_path)
		library.add_entry("Book Title 7", "Author 7", "7:89:01", cover_path)
		library.add_entry("Book Title 8", "Author 8", "8:90:12", cover_path)
		library.add_entry("Book Title 9", "Author 9", "9:01:23", cover_path)
		library.add_entry("Book Title 10", "Author 10", "10:12:34", cover_path)
		layout.addWidget(library, alignment=Qt.AlignmentFlag.AlignHCenter)
