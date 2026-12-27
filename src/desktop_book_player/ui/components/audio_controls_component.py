"""Playback controls that delegate backend commands to a service."""

from pathlib import Path

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QPushButton, QSlider, QStyle,
    QVBoxLayout, QWidget,
)

from desktop_book_player.services.playback_service import PlaybackService

#TODO volume controls & mute button do not function (add a signal)
#TODO playback speed slider does not function (add a signal)
#TODO playback speed should not be a slider, redesign element.
#TODO add default text to playback label
#TODO when audio has chapters (or multiple files) display the current chapter and progress through it, instead of whole book
#TODO forward/back through chapter buttons

class AudioControlsComponent(QWidget):
    """Presentation and user input only; playback belongs to the injected service."""

    playback_requested = Signal(object)  # None means the current selection.
    stop_requested = Signal()

    def __init__(
        self, parent: QWidget | None = None, *, service: PlaybackService
    ):
        super().__init__(parent)
        self.service = service

        layout = QVBoxLayout(self)
        self.playback_label = QLabel("Playback", self)
        self.playback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.playback_label.setStyleSheet(
            "QLabel { font-size: 16px; font-weight: bold; padding: 6px 12px;" "color: palette(text);"
            " border-radius: 6px; }"
        )
        layout.addWidget(self.playback_label)
        timeline = QHBoxLayout()
        self.elapsed_label = QLabel("0:00", self)
        self.duration_label = QLabel("0:00", self)
        self.seek_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.seek_slider.setAccessibleName("Playback position")
        self.seek_slider.setRange(0, 0)
        timeline.addWidget(self.elapsed_label)
        timeline.addWidget(self.seek_slider, 1)
        timeline.addWidget(self.duration_label)
        layout.addLayout(timeline)

        transport = QHBoxLayout()
        self.rewind_button = QPushButton("−30 s", self)
        self.rewind_button.setToolTip("Skip backward 30 seconds")
        self.play_button = QPushButton(self)
        self.stop_button = QPushButton("Stop", self)
        self.stop_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        self.forward_button = QPushButton("+30 s", self)
        self.forward_button.setToolTip("Skip forward 30 seconds")
        for button in (
            self.rewind_button, self.play_button, self.stop_button, self.forward_button
        ):
            transport.addWidget(button)
        transport.addStretch()

        self.speed_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.speed_slider.setAccessibleName("Playback speed")
        # Each integer slider position represents 0.05× playback speed.
        self.speed_slider.setRange(10, 40)
        self.speed_slider.setSingleStep(1)
        self.speed_slider.setPageStep(1)
        self.speed_slider.setMaximumWidth(140)
        self.speed_label = QLabel("1.00×", self)
        transport.addWidget(QLabel("Speed", self))
        transport.addWidget(self.speed_slider)
        transport.addWidget(self.speed_label)
        self.mute_button = QPushButton(self)
        self.mute_button.setCheckable(True)
        transport.addWidget(self.mute_button)
        self.volume_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.volume_slider.setAccessibleName("Volume")
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setMaximumWidth(140)
        transport.addWidget(self.volume_slider)
        layout.addLayout(transport)
        self.status_label = QLabel(self)
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.play_button.clicked.connect(lambda: self.playback_requested.emit(None))
        self.stop_button.clicked.connect(self.stop_requested.emit)
        self.rewind_button.clicked.connect(lambda: self.service.skip(-30_000))
        self.forward_button.clicked.connect(lambda: self.service.skip(30_000))
        self.seek_slider.sliderMoved.connect(
            lambda position: self.elapsed_label.setText(self._format_time(position))
        )
        self.seek_slider.sliderReleased.connect(
            lambda: self.service.seek(self.seek_slider.value())
        )
        self.seek_slider.valueChanged.connect(self._seek_changed)
        self.volume_slider.valueChanged.connect(
            lambda value: self.service.set_volume(value / 100)
        )
        self.mute_button.toggled.connect(self.service.set_muted)
        self.speed_slider.valueChanged.connect(self._request_rate)
        self.service.state_changed.connect(self._render_state)
        self.service.source_changed.connect(self.set_playback_text)
        self.set_playback_text(self.service.player.source().fileName() or "Playback")
        self._render_state()

    def set_playback_text(self, text: str) -> None:
        """Update the label above the playback bar."""
        self.playback_label.setText(text)

    def set_source(self, source: str | Path | QUrl) -> None:
        """Forward a source request to the service."""
        self.service.set_source(source)

    def _render_state(self) -> None:
        state = self.service.state
        self._duration_changed(state.duration)
        self._position_changed(state.position)
        self._state_changed(state.playing)
        self._volume_changed(state.volume)
        self._muted_changed(state.muted)
        self._rate_changed(state.rate)
        self.status_label.setText(state.error or ("" if state.available else "No audio loaded"))

    def _request_rate(self, value: int) -> None:
        self._rate_changed(value / 20)
        self.service.set_playback_rate(value / 20)

    @staticmethod
    def _format_time(milliseconds: int) -> str:
        seconds = max(0, milliseconds) // 1000
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes}:{seconds:02d}"

    def _seek_changed(self, position: int) -> None:
        # Keyboard/page-step seeking commits immediately; dragging commits on release.
        if not self.seek_slider.isSliderDown() and position != self.service.state.position:
            self.service.seek(position)

    def _position_changed(self, position: int) -> None:
        if not self.seek_slider.isSliderDown():
            self.seek_slider.blockSignals(True)
            self.seek_slider.setValue(position)
            self.seek_slider.blockSignals(False)
            self.elapsed_label.setText(self._format_time(position))

    def _duration_changed(self, duration: int) -> None:
        self.seek_slider.blockSignals(True)
        self.seek_slider.setRange(0, max(0, duration))
        self.seek_slider.blockSignals(False)
        self.duration_label.setText(self._format_time(duration))
        self._refresh_availability()

    def _state_changed(self, playing: bool) -> None:
        self.play_button.setText("Pause" if playing else "Play")
        icon = QStyle.StandardPixmap.SP_MediaPause if playing else QStyle.StandardPixmap.SP_MediaPlay
        self.play_button.setIcon(self.style().standardIcon(icon))
        self._refresh_availability()

    def _refresh_availability(self, *_args) -> None:
        available = self.service.state.available
        self.play_button.setEnabled(available)
        self.stop_button.setEnabled(available)
        seekable = available and self.service.state.seekable and self.service.state.duration > 0
        for control in (self.seek_slider, self.rewind_button, self.forward_button):
            control.setEnabled(seekable)

    def _volume_changed(self, volume: float) -> None:
        self.volume_slider.blockSignals(True)
        self.volume_slider.setValue(round(volume * 100))
        self.volume_slider.blockSignals(False)
        self.volume_slider.setToolTip(f"Volume: {round(volume * 100)}%")

    def _muted_changed(self, muted: bool) -> None:
        self.mute_button.blockSignals(True)
        self.mute_button.setChecked(muted)
        self.mute_button.blockSignals(False)
        self.mute_button.setText("Unmute" if muted else "Mute")

    def _rate_changed(self, rate: float) -> None:
        self.speed_slider.blockSignals(True)
        self.speed_slider.setValue(round(rate * 20))
        self.speed_slider.blockSignals(False)
        self.speed_label.setText(f"{rate:.2f}×")
        self.speed_slider.setToolTip(f"Playback speed: {rate:.2f}×")
