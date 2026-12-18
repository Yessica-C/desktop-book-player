"""Audio library data and service operations."""

from PySide6.QtCore import QObject, Signal

class LibraryService(QObject):
    entries_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.library_entries = []

    def add_entry(self, title, author, duration, cover_path, file_paths):
        entry = {
            "title": title,
            "author": author,
            "duration": duration,
            "cover_path": cover_path,
            "audio_file_paths": file_paths,
        }
        self.library_entries.append(entry)
        self.entries_changed.emit()

    def refresh_panel(self, panel) -> None:
        """Rewrite a library panel from the service's current entries."""
        panel.clear()
        for entry in self.library_entries:
            panel.add_entry(
                entry["title"],
                entry["author"],
                entry["duration"],
                entry["cover_path"],
            )

    def get_entries(self):
        return self.library_entries
