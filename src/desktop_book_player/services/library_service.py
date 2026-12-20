"""Audio library data and service operations."""

import json
import time

from PySide6.QtCore import QObject, Signal

from pathlib import Path
from platformdirs import user_data_dir

app_name = "Desktop Book Player"
app_author = "Yessica"  # Used mainly on Windows

class LibraryService(QObject):
    entries_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.library_entries = []
        self._next_entry_id = 1

    def add_entry(self, title, author, duration, cover_path, file_paths):
    #TODO read metadata for author, duration, cover.
        entry = {
            "id": self._next_entry_id,
            "playback_position": 0,  # Last played position in milliseconds.
            "last_played": time.time(),  # Unix timestamp in seconds.
            "title": title,
            "author": author,
            "duration": duration,
            "cover_path": cover_path,
            "audio_file_paths": file_paths,
        }
        self.library_entries.append(entry)
        self._next_entry_id += 1
        self.entries_changed.emit()
        self.save_to_file()

    def refresh_panel(self, panel) -> None:
        """Rewrite a library panel from the service's current entries."""
        panel.clear()
        for entry in self.library_entries:
            panel.add_entry(
                entry["title"],
                entry["author"],
                entry["duration"],
                entry["cover_path"],
                entry_id=entry["id"],
            )

    def get_filenames_for(self, entry_id):
        """Return the list of audio file paths for a given library entry."""
        if 0 <= entry_id < len(self.library_entries):
            return self.library_entries[entry_id]["audio_file_paths"]
        else:
            raise IndexError("Invalid library entry ID")

    def get_entries(self):
        return self.library_entries

    def save_to_file(self):
        # Get the OS-appropriate user data directory
        data_dir = Path(user_data_dir(app_name, app_author))

        # Create the directory if it doesn't exist yet
        data_dir.mkdir(parents=True, exist_ok=True)

        # Write file
        file_path = data_dir / "book_library.json"
        data = [self.jsonify_library_entry(entry) for entry in self.get_entries()]
        with open(file_path, "w") as f:
            json.dump(data, f)

    def load_from_file(self):
        """Restore all saved entries without triggering a save for each entry."""
        data_dir = Path(user_data_dir(app_name, app_author))
        file_path = data_dir / "book_library.json"

        try:
            with open(file_path, "r") as f:
                data = json.load(f)
        except FileNotFoundError:
            return

        if not isinstance(data, list):
            raise ValueError("Saved library must contain a list of entries")

        entries = []
        required_fields = {
            "id", "playback_position", "last_played", "title", "author",
            "duration", "cover_path", "audio_file_paths",
        }
        for item in data:
            entry = json.loads(item) if isinstance(item, str) else item
            if not isinstance(entry, dict) or not required_fields.issubset(entry):
                raise ValueError("Saved library entry is missing required fields")
            entries.append(entry)

        self.library_entries = entries
        self._next_entry_id = max((entry["id"] for entry in entries), default=0) + 1
        self.entries_changed.emit()

    def jsonify_library_entry(self, entry):
        """Serialize a library entry as a single JSON object."""
        return json.dumps({
            "id": entry["id"],
            "playback_position": entry["playback_position"],
            "last_played": entry["last_played"],
            "title": entry["title"],
            "author": entry["author"],
            "duration": entry["duration"],
            "cover_path": entry["cover_path"],
            "audio_file_paths": entry["audio_file_paths"],
        })

    def get_file_paths_for(self, entry_id):
        """Return the list of audio file paths for a given library entry."""
        if 0 <= entry_id < len(self.library_entries):
            return self.library_entries[entry_id]["audio_file_paths"]
        else:
            raise IndexError("Invalid library entry ID")

    def update_title(self, entry_id, new_title):
        #TODO add way to do this to UI, link with signals
        """Update the title of a library entry."""
        if 0 <= entry_id < len(self.library_entries):
            self.library_entries[entry_id]["title"] = new_title
            self.entries_changed.emit()
            self.save_to_file()
        else:
            raise IndexError("Invalid library entry ID")
