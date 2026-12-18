"""Reusable single-file import picker using the platform's native dialog."""

from PySide6.QtCore import QDir
from PySide6.QtWidgets import QFileDialog, QWidget


class ImportFileDialog(QFileDialog):
    """Emit ``fileSelected(str)`` on selection; cancellation emits no file.

    Qt uses the native file browser where supported, with its standard Qt
    fallback on platforms without one. Opening this dialog does not import
    or copy files; connect ``fileSelected`` to the import handler.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent, "Import audiobook", QDir.homePath())
        self.setFileMode(QFileDialog.FileMode.ExistingFile)
        self.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
        self.setNameFilters([
            "Audiobooks and audio (*.m4b *.m4a *.mp3 *.aac *.flac *.ogg *.opus *.wav *.wma)",
            "All files (*)",
        ])
