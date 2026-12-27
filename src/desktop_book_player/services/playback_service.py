"""Audio playback using Qt Multimedia."""

from dataclasses import dataclass, replace
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

from .library_service import LibraryService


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
    """Core data object that handles audio playback and state management."""

    state_changed = Signal()
    source_changed = Signal(str)

    def __init__(self, library_service: LibraryService, parent: QObject | None = None):
        #initialize fields
        super().__init__(parent)
        self.library_service = library_service
        self.audio_output = QAudioOutput(self)
        self.player = QMediaPlayer(self)
        self.state = PlaybackState()
    
        # TODO should be persistent
        self.selected_track = None 

        #TODO playback settings will eventually be peristent.
        #TODO playback speed here too
        #initialize playback settings
        self.audio_output.setVolume(self.state.volume)
        self.player.setAudioOutput(self.audio_output)

        #Setup signal connections
        self.player.playbackStateChanged.connect(self._update_state)
        self.player.sourceChanged.connect(self._update_state)
        self.player.sourceChanged.connect(self._source_changed)
        self.player.errorOccurred.connect(self._update_state)

        #emit initial signals
        self.source_changed.emit("No audio selected")

    def _source_changed(self, source: QUrl) -> None:
        """Notify listeners of the new source's filename (empty when cleared)."""
        self.source_changed.emit(source.fileName())

    def _update_state(self, *_args) -> None:
        self.state = replace(
            self.state,
            playing=self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState,
            available=not self.player.source().isEmpty(),
            error=self.player.errorString(),
        )
        self.state_changed.emit()

    def set_source(self, source: str | Path | QUrl) -> None:
        """Load an audio source without starting playback."""
        self.selected_track = None
        url = source if isinstance(source, QUrl) else QUrl.fromLocalFile(str(Path(source).resolve()))
        self.player.setSource(url)
        self.source_changed.emit(source)

    def toggle_playback(self, library_entry_id: int | None = None) -> None:
        """Play a new entry's first audio file, or toggle the current source."""
        if library_entry_id is not None and library_entry_id != self.selected_track:
            entry = next(
                (entry for entry in self.library_service.get_entries()
                 if entry["id"] == library_entry_id),
                None,
            )
            if entry is None:
                raise IndexError("Invalid library entry ID")
            if not entry["audio_file_paths"]:
                raise ValueError("Library entry has no audio files")
            self.set_source(entry["audio_file_paths"][0])
            self.selected_track = library_entry_id
            self.player.play()
        elif self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self._tick_timer.stop()
        elif not self.player.source().isEmpty():
            self.player.play()
            self._tick_timer = QTimer(self)
            self._tick_timer.setInterval(1000)
            self._tick_timer.timeout.connect(self.playback_tick)
            self._tick_timer.start()


    def stop(self) -> None:
        """Unload the current track and reset playback, keeping audio preferences."""
        self.selected_track = None
        self.player.stop()
        self.player.setSource(QUrl())
        self.state_changed.emit()
        self.source_changed.emit("No audio selected")
        self._tick_timer.stop()

    def playback_tick(self) -> None:
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.state = replace(
                self.state,
                position=self.player.position(),
                duration=self.player.duration(),
                seekable=self.player.isSeekable(),
            )
            self.state_changed.emit()
        else:
            self._tick_timer.stop()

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
