from PySide6 import QtCore, QtGui, QtWidgets

TITLE_LABEL_STYLE = "font-weight: bold;" \
                    "font-size: 16px;"
DETAIL_LABEL_STYLE = "font-weight: normal;" \
                    "font-size: 12px;"

# TODO no hooks or function here yet
class LibraryEntry(object):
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
        
        self.graphicsView = QtWidgets.QGraphicsView(parent=self.horizontalLayoutWidget)
        sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Policy.MinimumExpanding, QtWidgets.QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.graphicsView.sizePolicy().hasHeightForWidth())
        self.graphicsView.setSizePolicy(sizePolicy)
        self.graphicsView.setMinimumSize(QtCore.QSize(64, 64))
        self.graphicsView.setMaximumSize(QtCore.QSize(128, 128))
        self.graphicsView.setBaseSize(QtCore.QSize(64, 64))
        self.graphicsView.setObjectName("graphicsView")
        self.horizontalLayout.addWidget(self.graphicsView)

        self.line_2 = QtWidgets.QFrame(parent=self.horizontalLayoutWidget)
        self.line_2.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        self.line_2.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        self.line_2.setObjectName("line_2")
        self.horizontalLayout.addWidget(self.line_2)

        self.labels = QtWidgets.QVBoxLayout()
        self.labels.setSpacing(0)
        self.labels.setContentsMargins(0, 0, 0, 0)
        self.labels.setAlignment(QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.title = QtWidgets.QLabel(parent=self.horizontalLayoutWidget)
        self.author = QtWidgets.QLabel(parent=self.horizontalLayoutWidget)
        self.runtime = QtWidgets.QLabel(parent=self.horizontalLayoutWidget)
        for label in (self.title, self.author, self.runtime):
            label.setSizePolicy(
                QtWidgets.QSizePolicy.Policy.Preferred,
                QtWidgets.QSizePolicy.Policy.Fixed,
            )
        self.setLabelStyles(TITLE_LABEL_STYLE, DETAIL_LABEL_STYLE)
        self.labels.addWidget(self.title)
        self.labels.addWidget(self.author)
        self.labels.addWidget(self.runtime)
        self.labels.setObjectName("labels")
        self.horizontalLayout.addLayout(self.labels)

        self.line = QtWidgets.QFrame(parent=self.horizontalLayoutWidget)
        self.line.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        self.line.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        self.line.setObjectName("line")
        self.horizontalLayout.addWidget(self.line)

        self.play_button = QtWidgets.QPushButton(parent=self.horizontalLayoutWidget)
        self.play_button.setEnabled(True)
        self.play_button.setObjectName("playButton")
        self.horizontalLayout.addWidget(self.play_button)
        icon = QtWidgets.QStyle.StandardPixmap.SP_MediaPlay
        self.play_button.setIcon(self.play_button.style().standardIcon(icon))

        self.retranslateUi(Form)
        QtCore.QMetaObject.connectSlotsByName(Form)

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
