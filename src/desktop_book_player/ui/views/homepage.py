from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class Homepage(QWidget):
	def __init__(self, master=None, **kwargs):
		super().__init__(master)
		layout = QVBoxLayout(self)
		layout.addWidget(QLabel("Hello, World! - Homepage", self))
