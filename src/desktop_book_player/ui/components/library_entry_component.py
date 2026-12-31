from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets

TITLE_LABEL_STYLE = "font-weight: bold;" \
                    "font-size: 16px;"
DETAIL_LABEL_STYLE = "font-weight: normal;" \
                    "font-size: 12px;"

#TODO style play button
#TODO indicate playback progress visually on entry.

class _CoverView(QtWidgets.QGraphicsView):
    """Fit the image inside the space assigned by the existing layout."""

    def fitCover(self):
        if self.scene() is not None and self.scene().items():
            self.fitInView(self.scene().sceneRect(), QtCore.Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fitCover()


class _WrappingLabel(QtWidgets.QLabel):
    """Reserve enough height for wrapped text at the assigned width."""

    def _update_height(self):
        self.setMinimumHeight(0)
        self.setMinimumHeight(max(0, self.heightForWidth(self.width())))

    def setText(self, text: str) -> None:
        super().setText(text)
        self._update_height()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_height()


class LibraryEntryComponent(QtCore.QObject):
    """Reusable entry UI initialized with its book metadata."""

    playback_requested = QtCore.Signal(object)
    restart_requested = QtCore.Signal(object)
    rename_requested = QtCore.Signal(object, str)
    delete_requested = QtCore.Signal(object)
    new_cover_selected = QtCore.Signal(object, str)

    def __init__(
        self,
        form: QtWidgets.QWidget,
        title: str,
        author: str,
        duration: str,
        cover_image_path: str | Path | None,
        *,
        entry_id: int | None = None,
    ) -> None:
        super().__init__(form)
        self.entry_id = entry_id
        self.setupUi(form)
        self.play_button.clicked.connect(
            lambda: self.playback_requested.emit(self.entry_id)
        )
        self.setTitle(title)
        self.setAuthor(author)
        self.setRuntime(duration)
        self.setCoverImage(cover_image_path)

    def setupUi(self, Form):
        Form.setObjectName("Form")
        Form.resize(734, 616)
        Form.setMinimumSize(QtCore.QSize(600, 256))
        Form.setMouseTracking(True)
        self.horizontalLayoutWidget = QtWidgets.QWidget(parent=Form)
        self.horizontalLayoutWidget.setGeometry(QtCore.QRect(10, 100, 423, 131))
        self.horizontalLayoutWidget.setObjectName("horizontalLayoutWidget")
        self.horizontalLayout = QtWidgets.QHBoxLayout(self.horizontalLayoutWidget)
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setObjectName("horizontalLayout")
        
        self.graphicsView = _CoverView(parent=self.horizontalLayoutWidget)
        self.graphicsView.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graphicsView.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Independent width/height limits let the layout stretch this into a
        # rectangle. Keep the thumbnail square at the compact row size.
        self.graphicsView.setFixedSize(QtCore.QSize(128, 128))
        self.graphicsView.setObjectName("graphicsView")
        self._image_scene = QtWidgets.QGraphicsScene(self.graphicsView)
        self.graphicsView.setScene(self._image_scene)
        self.cover_container = QtWidgets.QWidget(self.horizontalLayoutWidget)
        self.cover_container.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Fixed,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )
        cover_layout = QtWidgets.QVBoxLayout(self.cover_container)
        cover_layout.setContentsMargins(5, 5, 5, 5)
        cover_layout.setSpacing(0)
        cover_layout.addWidget(self.graphicsView)
        self.horizontalLayout.addWidget(self.cover_container)

        self.line_2 = QtWidgets.QFrame(parent=self.horizontalLayoutWidget)
        self.line_2.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        self.line_2.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        self.line_2.setObjectName("line_2")
        self.line_2_container = QtWidgets.QWidget(self.horizontalLayoutWidget)
        self.line_2_container.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Fixed,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )
        line_2_layout = QtWidgets.QVBoxLayout(self.line_2_container)
        line_2_layout.setContentsMargins(0, 10, 0, 10)
        line_2_layout.setSpacing(0)
        line_2_layout.addWidget(self.line_2)
        self.horizontalLayout.addWidget(self.line_2_container)

        self.labels = QtWidgets.QVBoxLayout()
        self.labels.setSpacing(0)
        self.labels.setContentsMargins(0, 0, 0, 0)
        self.labels.setAlignment(QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.title = _WrappingLabel(parent=self.horizontalLayoutWidget)
        self.author = _WrappingLabel(parent=self.horizontalLayoutWidget)
        self.runtime = _WrappingLabel(parent=self.horizontalLayoutWidget)
        for label in (self.title, self.author, self.runtime):
            label.setWordWrap(True)
            label.setSizePolicy(
                QtWidgets.QSizePolicy.Policy.Ignored,
                QtWidgets.QSizePolicy.Policy.Fixed,
            )
            policy = label.sizePolicy()
            policy.setHeightForWidth(True)
            label.setSizePolicy(policy)
        self.setLabelStyles(TITLE_LABEL_STYLE, DETAIL_LABEL_STYLE)
        self.labels.addWidget(self.title)
        self.labels.addWidget(self.author)
        self.labels.addWidget(self.runtime)
        self.labels.setObjectName("labels")
        self.horizontalLayout.addLayout(self.labels, 1)

        self.line = QtWidgets.QFrame(parent=self.horizontalLayoutWidget)
        self.line.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        self.line.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        self.line.setObjectName("line")
        self.line_container = QtWidgets.QWidget(self.horizontalLayoutWidget)
        self.line_container.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Fixed,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )
        line_layout = QtWidgets.QVBoxLayout(self.line_container)
        line_layout.setContentsMargins(0, 10, 0, 10)
        line_layout.setSpacing(0)
        line_layout.addWidget(self.line)
        self.horizontalLayout.insertWidget(0, self.line_container)

        self.play_button_container = QtWidgets.QWidget(self.horizontalLayoutWidget)
        self.play_button_container.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Fixed,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )
        play_button_layout = QtWidgets.QVBoxLayout(self.play_button_container)
        play_button_layout.setContentsMargins(20, 10, 10, 10)
        play_button_layout.setSpacing(0)
        self.play_button = QtWidgets.QPushButton(parent=self.play_button_container)
        self.play_button.setEnabled(True)
        self.play_button.setObjectName("playButton")
        play_button_layout.addWidget(self.play_button)
        self.horizontalLayout.insertWidget(0, self.play_button_container)
        icon = QtWidgets.QStyle.StandardPixmap.SP_MediaPlay
        self.play_button.setIcon(self.play_button.style().standardIcon(icon))

        self.context_menu_button_container = QtWidgets.QWidget(self.horizontalLayoutWidget)
        self.context_menu_button_container.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Fixed,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )
        context_menu_layout = QtWidgets.QVBoxLayout(self.context_menu_button_container)
        context_menu_layout.setContentsMargins(10, 10, 20, 10)
        context_menu_layout.setSpacing(0)
        self.context_menu_button = QtWidgets.QToolButton(self.context_menu_button_container)
        self.context_menu_button.setObjectName("contextMenuButton")
        self.context_menu_button.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        self.context_menu = QtWidgets.QMenu(self.context_menu_button)
        
        #context menu actions
        self.rename_action = self.context_menu.addAction("Rename")
        self.rename_action.triggered.connect(self.rename)

        self.new_thumbnail_action = self.context_menu.addAction("Set Cover Image")
        self.new_thumbnail_action.triggered.connect(self.select_cover)

        self.restart_action = self.context_menu.addAction("Start From Beginning")
        self.restart_action.triggered.connect(self.restart)
        
        self.delete_action = self.context_menu.addAction("Delete")
        self.delete_action.triggered.connect(self.delete)

        self.context_menu_button.setMenu(self.context_menu)
        context_menu_layout.addWidget(self.context_menu_button)
        self.horizontalLayout.addWidget(self.context_menu_button_container)

        self.retranslateUi(Form)
        QtCore.QMetaObject.connectSlotsByName(Form)

    def rename(self) -> None:
        """Edit the current title, then request a persisted update."""
        editor = QtWidgets.QLineEdit(self.title.text(), self.horizontalLayoutWidget)
        editor.setStyleSheet(self.title.styleSheet())
        self.labels.replaceWidget(self.title, editor)
        self.title.hide()
        self.rename_action.setEnabled(False)

        def finish():
            # Saving rebuilds the row; disconnect before focus loss can repeat it.
            editor.editingFinished.disconnect(finish)
            new_title = editor.text().strip() or self.title.text()
            self.rename_requested.emit(self.entry_id, new_title)

        editor.editingFinished.connect(finish)
        editor.setFocus()
        editor.selectAll()

    def restart(self) -> None:
        """Request playback from the beginning of this entry."""
        self.restart_requested.emit(self.entry_id)

    def delete(self) -> None:
        """Request removal of this entry from the library."""
        self.delete_requested.emit(self.entry_id)

    def select_cover(self) -> None:
        """Open a file dialog to select a new cover image."""
        file_dialog = QtWidgets.QFileDialog(self.horizontalLayoutWidget)
        file_dialog.setWindowTitle("Select Cover Image")
        file_dialog.setNameFilter("Images (*.png *.jpg *.jpeg *.bmp *.gif)")
        file_dialog.setFileMode(QtWidgets.QFileDialog.FileMode.ExistingFile)
        if file_dialog.exec():
            selected_files = file_dialog.selectedFiles()
            if selected_files:
                new_cover_path = selected_files[0]
                self.new_cover_selected.emit(self.entry_id, new_cover_path)

    def setTitle(self, title: str) -> None:
        """Set the displayed book, file, or volume title."""
        self.title.setText(title)

    def setAuthor(self, author: str) -> None:
        """Set the displayed author."""
        self.author.setText(author)

    def setRuntime(self, runtime: str) -> None:
        """Set the runtime text, formatted by the caller (for example, '1:23:45')."""
        self.runtime.setText(runtime)

    def setCoverImage(self, image: str | Path | QtGui.QImage | QtGui.QPixmap | None) -> None:
        """Show a cover from a path/image, or the default cover with None.

        Invalid or null images raise ValueError without replacing the current cover.
        """
        if image is None:
            image = Path(__file__).resolve().parents[2] / "assets" / "images" / "no_cover.jpg"
        if isinstance(image, (str, Path)):
            pixmap = QtGui.QPixmap(str(image))
        elif isinstance(image, QtGui.QImage):
            pixmap = QtGui.QPixmap.fromImage(image)
        elif isinstance(image, QtGui.QPixmap):
            pixmap = image
        else:
            raise TypeError("image must be a path, QImage, QPixmap, or None")
        if pixmap.isNull():
            raise ValueError("Cannot display an invalid or empty cover image")
        self._image_scene.clear()
        item = self._image_scene.addPixmap(pixmap)
        item.setTransformationMode(QtCore.Qt.TransformationMode.SmoothTransformation)
        self._image_scene.setSceneRect(item.boundingRect())
        self.graphicsView.fitCover()

    def setLabelStyles(self, title_style: str, detail_style: str):
        """Apply Qt stylesheets to the title and shared author/runtime details."""
        self.title.setStyleSheet(title_style)
        self.author.setStyleSheet(detail_style)
        self.runtime.setStyleSheet(detail_style)

    def retranslateUi(self, Form):
        _translate = QtCore.QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "Form"))
        self.title.setText(_translate("Form", "BookNamePlaceholder"))
        self.author.setText(_translate("Form", "AuthorPlaceholder"))
        self.runtime.setText(_translate("Form", "RuntimePlaceholder"))
        self.play_button.setText(_translate("Form", "Play"))
        self.context_menu_button.setText(_translate("Form", "⋮"))
        self.context_menu_button.setToolTip(_translate("Form", "More options"))
        self.context_menu_button.setAccessibleName(_translate("Form", "More options"))
        self.rename_action.setText(_translate("Form", "Rename"))
