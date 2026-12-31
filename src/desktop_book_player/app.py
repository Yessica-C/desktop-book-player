"""Create and run the Qt Widgets application."""

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
)

from desktop_book_player.services import LibraryService
from desktop_book_player.services import PlaybackService
from desktop_book_player.ui import MainWindow


def main() -> int:
    #init application
    app = QApplication(sys.argv)
    app.setApplicationName("Desktop Book Player")

    icon_path = Path(__file__).resolve().parent / "assets" / "icon.png"
    app_icon = QIcon(str(icon_path))
    app.setWindowIcon(app_icon)

    #load core data & services
    library = LibraryService(app)
    library.load_from_file()

    #create main window
    window = MainWindow(library)
    window.setWindowIcon(app_icon)
    library.refresh_panel(window.homepage.library_panel)

    #connect ui signals
    window.homepage.library_panel.rename_requested.connect(library.update_title)
    window.homepage.library_panel.delete_requested.connect(library.delete_entry)
    window.homepage.library_panel.new_cover_selected.connect(library.set_thumbnail)
    window.import_dialog.fileSelected.connect(
        lambda filename: library.add_entry(
            Path(filename).name, "unknown", "unknown", None, [filename]
        )
    )
    library.entries_changed.connect(
        lambda: library.refresh_panel(window.homepage.library_panel)
    )

    #open window
    window.show()

    return app.exec()
