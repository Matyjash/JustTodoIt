from collections.abc import Callable

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QComboBox, QHBoxLayout, QPushButton

from src.settings.font import FontSettings
from src.settings.theme import CUSTOM_THEME_NAME, ThemeSettings
from src.ui.settings.custom_theme_dialog import CustomThemeDialog
from src.ui.settings.sections.setting import CONTROL_MIN_HEIGHT, Setting
from src.ui.theme.theme import Theme


SECTION_LABEL = "Appearance"


class Appearance(Setting):
    """Provides selectors for the application's theme and font."""

    def __init__(
        self,
        settings: dict,
        on_theme_changed: Callable[[Theme], None],
        on_font_changed: Callable[[str], None],
    ):
        self.settings = settings
        self.on_theme_changed = on_theme_changed
        self.on_font_changed = on_font_changed

    def is_available(self) -> bool:
        return True

    def add_to_layout(self, layout) -> None:
        content = self.create_section(layout, SECTION_LABEL)

        themes = ThemeSettings.get_available_theme_names(self.settings)
        theme_selector = QComboBox()
        theme_selector.addItems(themes)
        theme_selector.setCurrentText(ThemeSettings.get_selected_theme_name(self.settings))
        theme_selector.currentTextChanged.connect(self._on_theme_changed)
        self.add_control(content, "Theme", theme_selector)

        label = "Edit custom theme" if CUSTOM_THEME_NAME in themes else "Set custom theme"
        self.custom_button = QPushButton(label)
        self.custom_button.setObjectName("secondaryButton")
        self.custom_button.setMinimumHeight(CONTROL_MIN_HEIGHT)
        self.custom_button.setCursor(Qt.PointingHandCursor)
        self.custom_button.clicked.connect(self._edit_custom_theme)
        button_row = QHBoxLayout()
        button_row.setSpacing(0)
        button_row.addWidget(self.custom_button, stretch=1)
        button_row.addStretch(1)
        content.addLayout(button_row)

        font_selector = QComboBox()
        font_selector.addItems(FontSettings.get_available_font_names())
        font_selector.setCurrentText(FontSettings.get_selected_font_name(self.settings))
        font_selector.currentTextChanged.connect(self._on_font_changed)
        self.add_control(content, "Font", font_selector)

    def _on_font_changed(self, font_name: str) -> None:
        font = FontSettings.select_font(self.settings, font_name)
        self.on_font_changed(font)

    def _on_theme_changed(self, theme_name: str) -> None:
        theme = ThemeSettings.select_theme(self.settings, theme_name)
        self.on_theme_changed(theme)

    def _edit_custom_theme(self) -> None:
        current = ThemeSettings.get_custom_theme(self.settings) or ThemeSettings.get_selected_theme(self.settings)
        dialog = CustomThemeDialog(current, self.custom_button.window())
        if dialog.exec_():
            theme = ThemeSettings.save_custom_theme(self.settings, dialog.theme)
            self.on_theme_changed(theme)
        dialog.deleteLater()
