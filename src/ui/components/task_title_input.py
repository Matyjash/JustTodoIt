from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QLabel, QLineEdit, QVBoxLayout, QWidget

from src.tasks.task import Task
from src.ui.theme.theme import Theme


COUNTER_FONT_SIZE_PT = 8
COUNTER_SPACING = 2


class TaskTitleInput(QWidget):
    """Task title field with a length limit and live character counter."""

    def __init__(self, theme: Theme, text: str = "", parent=None, *, show_counter: bool = True):
        super().__init__(parent)
        self.input_field = QLineEdit()
        self.input_field.setMaxLength(Task.MAX_TITLE_LENGTH)
        self.input_field.setAccessibleName("Todo title")
        self.input_field.setStyleSheet(
            f"QLineEdit {{ color: {theme.text_color}; padding: {theme.input_padding}; border: 1px solid {theme.border_color}; border-radius: {theme.input_border_radius}; }}"
            f"QLineEdit::placeholder {{ color: {theme.text_color}; }}"
        )
        self.counter = QLabel()
        self.counter.setAlignment(Qt.AlignRight)
        self.counter.setStyleSheet(
            f"color: {theme.text_color}; font-size: {COUNTER_FONT_SIZE_PT}pt;"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(COUNTER_SPACING)
        layout.addWidget(self.input_field)
        layout.addWidget(self.counter)
        self.counter.setVisible(show_counter)
        self.setFocusProxy(self.input_field)
        self.input_field.textChanged.connect(self._update_counter)
        self.input_field.setText(text)
        self._update_counter(self.input_field.text())

    def _update_counter(self, text: str) -> None:
        self.counter.setText(f"{len(text)} / {Task.MAX_TITLE_LENGTH}")
