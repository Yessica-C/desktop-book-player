"""A top-aligned, scrollable list of library entries."""

from pathlib import Path

from PySide6 import QtCore, QtWidgets

from desktop_book_player.ui.components.library_entry_component import LibraryEntryComponent


class LibraryPanelComponent(QtWidgets.QScrollArea):
    """Own entry widgets and keep horizontal separators between adjacent rows.

    ``add_entry()`` accepts the entry metadata and returns the populated UI
    for play-button wiring or removal. Long lists scroll inside the panel
    without increasing the containing window's minimum height.
    """

    playback_requested = QtCore.Signal(object)
    restart_requested = QtCore.Signal(object)
    rename_requested = QtCore.Signal(object, str)
    delete_requested = QtCore.Signal(object)
    new_cover_selected = QtCore.Signal(object, str)

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Fixed,
            QtWidgets.QSizePolicy.Policy.Expanding,
        )
        self._contents = QtWidgets.QWidget()
        self.setWidget(self._contents)
        self._entries: list[tuple[LibraryEntryComponent, QtWidgets.QWidget]] = []
        self._layout = QtWidgets.QVBoxLayout(self._contents)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)
        self._layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        self._layout.setSizeConstraint(
            QtWidgets.QLayout.SizeConstraint.SetMinAndMaxSize
        )

    def sizeHint(self) -> QtCore.QSize:
        """Keep the natural row width with clearance for a vertical scrollbar."""
        hint = super().sizeHint()
        contents_hint = self._contents.sizeHint().expandedTo(
            self._contents.minimumSizeHint()
        )
        spacing = max(0, self.style().pixelMetric(
            QtWidgets.QStyle.PixelMetric.PM_ScrollView_ScrollBarSpacing, None, self
        ))
        # Reserve scrollbar space even for short lists to keep the width stable.
        hint.setWidth(
            contents_hint.width()
            + self.verticalScrollBar().sizeHint().width()
            + spacing + 2 * self.frameWidth() + 10
        )
        return hint

    @property
    def entries(self) -> tuple[LibraryEntryComponent, ...]:
        """Return the entry UIs in display order."""
        return tuple(entry for entry, _ in self._entries)

    def add_entry(
        self,
        title: str,
        author: str,
        duration: str,
        cover_image_path: str | Path | None,
        *,
        entry_id: int | None = None,
    ) -> LibraryEntryComponent:
        """Append a populated row; duration is caller-formatted (e.g. '1:23:45')."""
        row = QtWidgets.QWidget(self._contents)
        entry = LibraryEntryComponent(
            row, title, author, duration, cover_image_path, entry_id=entry_id
        )
        entry.playback_requested.connect(self.playback_requested.emit)
        entry.restart_requested.connect(self.restart_requested.emit)
        entry.rename_requested.connect(self.rename_requested.emit)
        entry.delete_requested.connect(self.delete_requested.emit)
        entry.new_cover_selected.connect(self.new_cover_selected.emit)
        # setupUi reserves a 256px-tall standalone form. Embedded rows should
        # instead derive their height from the cover, labels and controls.
        row.setMinimumHeight(0)

        # The existing entry UI positions its content with setGeometry. Give
        # that content a layout so it follows the width assigned by the panel.
        row_layout = QtWidgets.QVBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.addWidget(entry.horizontalLayoutWidget)
        row.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )

        if self._entries:
            separator_container = QtWidgets.QWidget(self._contents)
            separator_layout = QtWidgets.QHBoxLayout(separator_container)
            separator_layout.setContentsMargins(10, 0, 10, 0)
            separator_layout.setSpacing(0)
            separator = QtWidgets.QFrame(separator_container)
            separator.setFrameShape(QtWidgets.QFrame.Shape.HLine)
            separator.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
            separator_layout.addWidget(separator)
            self._layout.addWidget(separator_container)
        self._entries.append((entry, row))
        self._layout.addWidget(row)
        self.updateGeometry()
        return entry

    def remove_entry(self, entry: LibraryEntryComponent) -> None:
        """Delete a row and its adjoining separator; reject unknown entries."""
        index = next(
            (i for i, (existing, _) in enumerate(self._entries) if existing is entry),
            None,
        )
        if index is None:
            raise ValueError("entry does not belong to this panel")

        self._entries.pop(index)
        self._delete_item(2 * index)
        if self._entries:
            self._delete_item(0 if index == 0 else 2 * index - 1)
        self.updateGeometry()

    def clear(self) -> None:
        """Delete all rows and separators, leaving an empty panel."""
        self._entries.clear()
        while self._layout.count():
            self._delete_item(0)

    def _delete_item(self, index: int) -> None:
        item = self._layout.takeAt(index)
        if item is None:
            return
        widget = item.widget()
        if widget is not None:
            widget.hide()
            widget.deleteLater()
