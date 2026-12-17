from dataclasses import replace
from functools import partial

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QIcon, QPainter, QPixmap
from PyQt5.QtWidgets import (
    QColorDialog, QFormLayout, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)

from src.ui.components.title_bar import TitleBar
from src.ui.components.window_drag import DraggableDialog
from src.ui.icons import create_icon
from src.ui.settings.sections.setting import (
    CONTROL_MIN_HEIGHT, CONTROL_MIN_WIDTH, SECTION_MARGINS, SECTION_SPACING,
)
from src.ui.theme.theme import THEME_COLOR_FIELDS, Theme


DIALOG_TITLE = "Custom theme"
SWATCH_BORDER_WIDTH = 1


class ThemePreview(QFrame):
    """Shows the draft colors together in a sample task."""

    def __init__(self, theme: Theme):
        super().__init__()
        self.setObjectName("preview")
        layout = QVBoxLayout(self)
        heading = QLabel("Preview")
        heading.setObjectName("heading")
        layout.addWidget(heading)
        task = QFrame()
        task.setObjectName("task")
        row = QHBoxLayout(task)
        self.icons = {}
        for name in ("check", "edit", "delete"):
            icon = QLabel()
            icon.setObjectName(name)
            icon.setAlignment(Qt.AlignCenter)
            icon.setFixedSize(theme.task_row_button_size, theme.task_row_button_size)
            self.icons[name] = icon
            row.addWidget(icon)
            if name == "check":
                row.addWidget(QLabel("Plan tomorrow"), stretch=1)
        layout.addWidget(task)
        self.set_theme(theme)

    def set_theme(self, theme: Theme) -> None:
        self.setStyleSheet(
            f"QFrame#preview {{ background: {theme.background_color}; }}"
            f"QLabel#heading {{ background: {theme.lead_color}; color: {theme.button_text_color}; "
            f"padding: {theme.input_padding}; font-weight: bold; }}"
            f"QFrame#task {{ background: {theme.surface_color}; border: 1px solid {theme.border_color}; "
            f"border-radius: {theme.list_border_radius}; }}"
            f"QLabel {{ color: {theme.text_color}; border-radius: {theme.task_row_button_border_radius}px; }}"
            f"QLabel#check {{ background: {theme.accept_color}; }}"
            f"QLabel#edit {{ background: {theme.neutral_color}; }}"
            f"QLabel#delete {{ background: {theme.decline_color}; }}"
        )
        size = theme.task_row_button_size - 2 * theme.task_row_button_padding
        for name, label in self.icons.items():
            label.setPixmap(create_icon(name, theme.button_text_color).pixmap(size, size))


class CustomThemeDialog(DraggableDialog):
    """Edits a draft palette without changing the active theme."""

    def __init__(self, theme: Theme, parent):
        super().__init__(parent)
        self.theme = theme
        self.swatch_border = QColor(theme.neutral_color)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setWindowTitle(DIALOG_TITLE)
        self.setObjectName("customThemeDialog")
        self.setMinimumWidth(parent.width())
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        title = TitleBar(DIALOG_TITLE, theme)
        title.add_close_button(self.reject)
        layout.addWidget(title)

        content = QVBoxLayout()
        content.setContentsMargins(*SECTION_MARGINS)
        content.setSpacing(SECTION_SPACING)
        self.preview = ThemePreview(theme)
        content.addWidget(self.preview)
        content.addWidget(self._create_color_controls())
        content.addLayout(self._create_actions())
        layout.addLayout(content)

    def _create_color_controls(self) -> QFrame:
        card = QFrame()
        card.setObjectName("settingsSection")
        form = QFormLayout(card)
        form.setContentsMargins(*SECTION_MARGINS)
        form.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        for field, label in THEME_COLOR_FIELDS.items():
            button = QPushButton()
            button.setObjectName("secondaryButton")
            button.setAccessibleName(label)
            button.setMinimumSize(CONTROL_MIN_WIDTH, CONTROL_MIN_HEIGHT)
            button.setCursor(Qt.PointingHandCursor)
            button.setAutoDefault(False)
            self._show_color(button, QColor(getattr(self.theme, field)))
            button.clicked.connect(partial(self._pick_color, field, button))
            form.addRow(label, button)
        return card

    def _show_color(self, button: QPushButton, color: QColor) -> None:
        swatch = QPixmap(button.iconSize())
        swatch.fill(self.swatch_border)
        painter = QPainter(swatch)
        inset = SWATCH_BORDER_WIDTH
        painter.fillRect(swatch.rect().adjusted(inset, inset, -inset, -inset), color)
        painter.end()
        button.setIcon(QIcon(swatch))
        button.setText(color.name().upper())

    def _pick_color(self, field: str, button: QPushButton) -> None:
        current = QColor(getattr(self.theme, field))
        color = QColorDialog.getColor(current, self, button.accessibleName())
        if color.isValid():
            self.theme = replace(self.theme, **{field: color.name()})
            self._show_color(button, color)
            self.preview.set_theme(self.theme)

    def _create_actions(self) -> QHBoxLayout:
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("secondaryButton")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save and apply")
        save.setObjectName("primaryButton")
        save.setDefault(True)
        save.clicked.connect(self.accept)
        for button in (cancel, save):
            button.setCursor(Qt.PointingHandCursor)
            button.setMinimumHeight(CONTROL_MIN_HEIGHT)
            actions.addWidget(button)
        return actions
