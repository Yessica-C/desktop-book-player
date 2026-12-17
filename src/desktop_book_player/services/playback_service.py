"""Playback service interface; backend implementation is intentionally pending."""

from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal


@dataclass(frozen=True)
class PlaybackState:
    """UI-facing playback snapshot. Positions and duration are milliseconds."""

    position: int = 0
    duration: int = 0
    playing: bool = False
    available: bool = False
    seekable: bool = False
    volume: float = 0.75
    muted: bool = False
    rate: float = 1.0
    error: str = ""


class PlaybackService(QObject):
    """Placeholder commands and state contract, without a media backend.

    A future backend should replace ``state`` and emit ``state_changed`` when
    playback changes. Commands currently do nothing, including loading audio.
    """

    state_changed = Signal()

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self.state = PlaybackState()

    def set_source(self, source: str | Path | QUrl) -> None:
        """TODO: Load an audio source without starting playback."""

    def toggle_playback(self) -> None:
        """TODO: Play or pause the current source."""

    def stop(self) -> None:
        """TODO: Stop playback."""

    def seek(self, position: int) -> None:
        """TODO: Seek to a position in milliseconds."""

    def skip(self, offset: int) -> None:
        """TODO: Skip by an offset in milliseconds, clamping to valid bounds."""

    def set_volume(self, volume: float) -> None:
        """TODO: Set output volume between zero and one."""

    def set_muted(self, muted: bool) -> None:
        """TODO: Set output mute state."""

    def set_playback_rate(self, rate: float) -> None:
        """TODO: Set the playback speed multiplier."""
