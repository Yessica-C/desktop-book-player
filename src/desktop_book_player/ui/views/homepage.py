import PySide6
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from PySide6.QtCore import Qt, qVersion


class Homepage(QWidget):
    def __init__(self, master=None, **kwargs):
        super().__init__(master)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Hello, World! - Homepage", self))
        layout.addWidget(QLabel("Pyside Version: " + PySide6.__version__, self))
