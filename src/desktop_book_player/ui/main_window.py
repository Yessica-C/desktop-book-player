from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QMenuBar, QVBoxLayout, QWidget

from desktop_book_player.services.playback_service import PlaybackService
from desktop_book_player.services.library_service import LibraryService
from desktop_book_player.ui.views.homepage import Homepage
from desktop_book_player.ui.components.audio_controls_component import AudioControlsComponent
from desktop_book_player.ui.dialouges.import_file_dialog import ImportFileDialog


class MainWindow(QMainWindow):
    """The main window of the application."""

    def __init__(self, library_service: LibraryService):
        super().__init__()
        self.setWindowTitle("Desktop Book Player")
        self.resize(1280, 720)
        self.import_dialog = ImportFileDialog(self)
        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        navbar = self.buildNavBar()
        layout.addWidget(navbar, 0)
        self.homepage = Homepage(central_widget)
        layout.addWidget(self.homepage, 1)

        controls_container = QWidget(central_widget)
        controls_layout = QHBoxLayout(controls_container)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(0)
        controls_layout.addStretch(1)
        self.playback_service = PlaybackService(library_service, self)
        self.audio_controls_component = AudioControlsComponent(
            controls_container, service=self.playback_service
        )
        self.audio_controls_component.playback_requested.connect(
            self.playback_service.toggle_playback
        )
        self.audio_controls_component.stop_requested.connect(self.playback_service.stop)
        self.homepage.library_panel.playback_requested.connect(
            self.playback_service.toggle_playback
        )

        self.homepage.library_panel.restart_requested.connect(
            self.playback_service.play_entry_from_beginning
        )
        controls_layout.addWidget(self.audio_controls_component, 8)
        controls_layout.addStretch(1)
        layout.addWidget(controls_container)

        self.setCentralWidget(central_widget)

    def buildNavBar(self):
        """Build the navigation bar with buttons for different views."""
        nav_bar = QMenuBar(self)

        #file
        file_button = nav_bar.addMenu("File")
        import_action = file_button.addAction("Import…")
        import_action.setShortcut("Ctrl+O")
        import_action.triggered.connect(self.show_import_dialog)

        #preferences
        pref_button = nav_bar.addMenu("Preferences")
        return nav_bar

    def show_import_dialog(self) -> None:
        """Open the file picker without blocking the application's event loop."""
        self.import_dialog.open()
