"""Audio library data and service operations."""

import json
import logging
import time
from uuid import uuid4

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QImage
from tinytag import TinyTag, TinyTagException

from pathlib import Path
from platformdirs import user_data_dir

app_name = "Desktop Book Player"
app_author = "Yessica"  # Used mainly on Windows
logger = logging.getLogger(__name__)

class LibraryService(QObject):
    entries_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.library_entries = []
        self._next_entry_id = 1

    def add_entry(self, title, author, duration, cover_path, file_paths):
        file_paths = [str(path) for path in file_paths]
        author, title, duration, cover_path = self._read_metadata(
            file_paths, author, title, duration, cover_path
        )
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

    def _read_metadata(self, file_paths, author, title, duration, cover_path):
        """Read book metadata, keeping supplied values when tags are unavailable."""
        metadata_author = None
        metadata_title = None
        total_seconds = 0.0
        complete_duration = bool(file_paths)
        cover = None
        for file_path in file_paths:
            try:
                tag = TinyTag.get(file_path, image=cover is None)
            except (OSError, TinyTagException) as exc:
                logger.warning("Cannot read audio metadata from %s: %s", file_path, exc)
                complete_duration = False
                continue
            if metadata_author is None:
                metadata_author = tag.albumartist or tag.artist
            if metadata_title is None:
                metadata_title = tag.title
            if tag.duration is None:
                complete_duration = False
            else:
                total_seconds += tag.duration
            if cover is None:
                image = tag.images.any
                if image is not None:
                    candidate = QImage.fromData(image.data)
                    if not candidate.isNull():
                        cover = candidate
        if metadata_title:
            title = metadata_title
        if metadata_author:
            author = metadata_author
        if complete_duration:
            hours, remainder = divmod(int(total_seconds), 3600)
            minutes, seconds = divmod(remainder, 60)
            duration = f"{hours}:{minutes:02d}:{seconds:02d}"
            if hours == 0:
                duration = f"{minutes}:{seconds:02d}"
        if cover is not None:
            try:
                cover_dir = Path(user_data_dir(app_name, app_author)) / "covers"
                cover_dir.mkdir(parents=True, exist_ok=True)
                destination = cover_dir / f"{uuid4().hex}.png"
                if cover.save(str(destination)):
                    cover_path = str(destination)
                else:
                    logger.warning("Cannot save embedded cover to %s", destination)
            except OSError as exc:
                logger.warning("Cannot save embedded cover: %s", exc)
        return author, title, duration, str(cover_path) if cover_path is not None else None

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

    def delete_entry(self, entry_id):
        """Remove a library entry by its stored ID"""

        #get reference of entry to be deleted
        entry = self._get_entry(entry_id)

        #if a thumbnail was generated for this entry, delete it from disk
        if entry["cover_path"] and Path(entry["cover_path"]).exists():
            try:
                Path(entry["cover_path"]).unlink()
            except OSError as exc:
                logger.warning("Cannot delete cover image %s: %s", entry["cover_path"], exc)

        #rebuild entry list without the entry to be deleted.
        if not self.entry_exists(entry_id):
            raise IndexError(f"Invalid library entry ID (entry_id={entry_id})")
        self.library_entries = [
            entry for entry in self.library_entries if entry["id"] != entry_id
        ]
        
        #emit update and save library file                
        self.entries_changed.emit()
        self.save_to_file()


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
    
    def entry_exists(self, entry_id):
        """Return whether an entry with the given ID exists in the library."""
        return any(entry["id"] == entry_id for entry in self.library_entries)

    def _get_entry(self, entry_id):
        """Look up an entry by its stored ID, not its list index."""
        if not self.entry_exists(entry_id):
            raise IndexError(f"Invalid library entry ID (entry_id={entry_id})")
        return next(entry for entry in self.library_entries if entry["id"] == entry_id)

    def get_entry_last_played_pos(self, entry_id):
        """Return the last playback position for a given library entry."""
        return self._get_entry(entry_id)["playback_position"]
        #TODO add smart logic here, like skipping back 30 seconds based on last time played.
    
    def get_file_paths_for(self, entry_id):
        """Return the list of audio file paths for a given library entry."""
        return self._get_entry(entry_id)["audio_file_paths"]
        
    def update_playback_position(self, entry_id, position):
        """Update the last playback position for a library entry."""
        self._get_entry(entry_id)["playback_position"] = position
        self.save_to_file()
        
    def update_title(self, entry_id, new_title):
        """Update the title of a library entry."""
        self._get_entry(entry_id)["title"] = new_title
        self.save_to_file()
        self.entries_changed.emit()

    def set_thumbnail(self, entry_id, thumbnail_path):
        """Update the thumbnail of a library entry."""
        self._get_entry(entry_id)["cover_path"] = thumbnail_path
        self.entries_changed.emit()
        self.save_to_file()
