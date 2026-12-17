from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QVBoxLayout, QWidget

from desktop_book_player.services.playback_service import PlaybackService
from desktop_book_player.ui.views.homepage import Homepage
from desktop_book_player.ui.widgets.control_component import ControlComponent


class MainWindow(QMainWindow):
    """The main window of the application."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Desktop Book Player")
        self.resize(1280, 720)
        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(Homepage(central_widget), 1)

        controls_container = QWidget(central_widget)
        controls_layout = QHBoxLayout(controls_container)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(0)
        controls_layout.addStretch(1)
        self.playback_service = PlaybackService(self)
        self.control_component = ControlComponent(
            controls_container, service=self.playback_service
        )
        controls_layout.addWidget(self.control_component, 8)
        controls_layout.addStretch(1)
        layout.addWidget(controls_container)

        self.setCentralWidget(central_widget)
