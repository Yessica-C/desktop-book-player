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
    playback_position_changed = Signal(int, int)

    def __init__(self, library_service: LibraryService, parent: QObject | None = None):
        #initialize fields
        super().__init__(parent)
        self.library_service = library_service
        self.audio_output = QAudioOutput(self)
        self.player = QMediaPlayer(self)
        self.state = PlaybackState()
        self._pending_start: tuple[int, bool] | None = None
        self._tick_timer = QTimer(self)
        self._tick_timer.setInterval(1000)
        self._tick_timer.timeout.connect(self.playback_tick)
    
        # TODO should be persistent, find most recently played track in library and set it on launch
        self.selected_track = None 

        #TODO playback settings will eventually be peristent.
        #TODO playback speed here too
        #initialize playback settings
        self.audio_output.setVolume(self.state.volume)
        self.player.setAudioOutput(self.audio_output)

        #Setup signal connections
        self.player.playbackStateChanged.connect(self._sync_tick_timer)
        self.player.playbackStateChanged.connect(self._update_state)
        self.player.sourceChanged.connect(self._update_state)
        self.player.sourceChanged.connect(self._source_changed)
        self.player.errorOccurred.connect(self._update_state)
        self.player.positionChanged.connect(self._update_state)
        self.player.durationChanged.connect(self._update_state)
        self.player.seekableChanged.connect(self._update_state)
        self.player.mediaStatusChanged.connect(self._finish_loading)
        self.player.seekableChanged.connect(self._finish_loading)
        self.player.durationChanged.connect(self._finish_loading)
        self.player.errorOccurred.connect(self._cancel_pending_start)

        #emit initial signals
        self.source_changed.emit("No audio selected")

    def _sync_tick_timer(self, state: QMediaPlayer.PlaybackState) -> None:
        """Run the one-second tick only while the player is playing."""
        if state == QMediaPlayer.PlaybackState.PlayingState:
            if not self._tick_timer.isActive():
                self._tick_timer.start()
        else:
            self._tick_timer.stop()

    def _source_changed(self, source: QUrl) -> None:
        """Notify listeners of the new source's filename (empty when cleared)."""
        self.source_changed.emit(source.fileName())

    def _update_state(self, *_args) -> None:
        self.state = replace(
            self.state,
            playing=self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState,
            available=not self.player.source().isEmpty(),
            error=self.player.errorString(),
            position=self.player.position(),
            duration=self.player.duration(),
            seekable=self.player.isSeekable(),
        )
        self.state_changed.emit()

    def set_source(self, source: str | Path | QUrl) -> None:
        """Load an audio source without starting playback."""
        self.selected_track = None
        self._pending_start = None
        url = source if isinstance(source, QUrl) else QUrl.fromLocalFile(str(Path(source).resolve()))
        self.player.setSource(url)

    def _cancel_pending_start(self, *_args) -> None:
        self._pending_start = None

    def _finish_loading(self, *_args) -> None:
        """Restore the requested position before starting a newly loaded source."""
        status = self.player.mediaStatus()
        if status == QMediaPlayer.MediaStatus.InvalidMedia:
            self._cancel_pending_start()
            return
        if self._pending_start is None or status not in (
            QMediaPlayer.MediaStatus.LoadedMedia,
            QMediaPlayer.MediaStatus.BufferedMedia,
        ):
            return
        position, autoplay = self._pending_start
        if position > 0 and (not self.player.isSeekable() or self.player.duration() <= 0):
            return
        # Clear first: setPosition/play can synchronously emit player signals.
        self._pending_start = None
        self.player.setPosition(max(0, min(position, self.player.duration())))
        if autoplay:
            self.player.play()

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
            
            pos = self.library_service.get_entry_last_played_pos(self.selected_track)
            self._pending_start = (pos, True)
            self._finish_loading()
        elif self._pending_start is not None:
            position, autoplay = self._pending_start
            self._pending_start = (position, not autoplay)
        elif self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        elif not self.player.source().isEmpty():
            self.player.play()


    def play_entry_from_beginning(self, entry_id: int) -> None:
        """Reset an entry's saved position and start playback."""
        self.stop()
        self.library_service.update_playback_position(entry_id, 0)
        self.toggle_playback(entry_id)

    def stop(self) -> None:
        """Unload the current track and reset playback, keeping audio preferences."""
        self.selected_track = None
        self._pending_start = None
        self.player.stop()
        self.player.setSource(QUrl())
        self.state_changed.emit()
        self.source_changed.emit("No audio selected")

    def playback_tick(self) -> None:
        """Publish and save playback progress once per second while playing."""
        if self.player.playbackState() != QMediaPlayer.PlaybackState.PlayingState:
            self._tick_timer.stop()
            return
        self._update_state()
        self.playback_position_changed.emit(self.state.position, self.state.duration)
        if(self.selected_track is not None):
            self.library_service.update_playback_position(self.selected_track, self.state.position)

    def seek(self, position: int):
        """Seek to a position in milliseconds, clamped to the current track."""
        if self.state.available and self.state.seekable:
            self.player.setPosition(max(0, min(position, self.state.duration)))
            return True
        return False

    def skip(self, offset: int) -> None:
        """Skip by an offset in milliseconds, clamping to valid bounds."""
        self.seek(self.player.position() + offset)

    def set_volume(self, volume: float) -> None:
        """TODO: Set output volume between zero and one."""

    def set_muted(self, muted: bool) -> None:
        """TODO: Set output mute state."""

    def set_playback_rate(self, rate: float) -> None:
        """TODO: Set the playback speed multiplier."""
