from dataclasses import replace

from PyQt5.QtGui import QColor

from src.settings.settings_storage import SettingsStorage
from src.ui.theme.registry import THEMES
from src.ui.theme.theme import DEFAULT_THEME, DEFAULT_THEME_NAME, THEME_COLOR_FIELDS, Theme


THEME_SETTING_KEY = "theme"
CUSTOM_THEME_NAME = "Custom"
CUSTOM_THEME_KEY = "custom_theme"


class ThemeSettings:
    """Manages available themes and the selected theme setting."""

    @staticmethod
    def get_available_theme_names(settings: dict | None = None) -> tuple[str, ...]:
        if settings is None:
            settings = SettingsStorage.load_settings()
        if ThemeSettings.get_custom_theme(settings) is None:
            return tuple(THEMES)
        return (*THEMES, CUSTOM_THEME_NAME)

    @staticmethod
    def load_selected_theme() -> Theme:
        return ThemeSettings.get_selected_theme(SettingsStorage.load_settings())

    @staticmethod
    def select_theme(settings: dict, theme_name: str) -> Theme:
        settings[THEME_SETTING_KEY] = theme_name
        SettingsStorage.save_settings(settings)
        return ThemeSettings.get_selected_theme(settings)

    @staticmethod
    def get_selected_theme_name(settings: dict) -> str:
        theme_name = settings.get(THEME_SETTING_KEY, DEFAULT_THEME_NAME)
        if theme_name in ThemeSettings.get_available_theme_names(settings):
            return theme_name
        return DEFAULT_THEME_NAME

    @staticmethod
    def get_selected_theme(settings: dict) -> Theme:
        name = ThemeSettings.get_selected_theme_name(settings)
        return ThemeSettings.get_theme(name, settings)

    @staticmethod
    def get_theme(theme_name: str | None, settings: dict | None = None) -> Theme:
        if theme_name == CUSTOM_THEME_NAME:
            if settings is None:
                settings = SettingsStorage.load_settings()
            return ThemeSettings.get_custom_theme(settings) or DEFAULT_THEME
        return THEMES.get(theme_name, DEFAULT_THEME)

    @staticmethod
    def get_custom_theme(settings: dict) -> Theme | None:
        saved = settings.get(CUSTOM_THEME_KEY)
        if not isinstance(saved, dict):
            return None

        colors = {}
        for field in THEME_COLOR_FIELDS:
            value = saved.get(field)
            if isinstance(value, str) and QColor.isValidColor(value):
                colors[field] = QColor(value).name()
        return replace(DEFAULT_THEME, **colors) if colors else None

    @staticmethod
    def save_custom_theme(settings: dict, theme: Theme) -> Theme:
        settings[CUSTOM_THEME_KEY] = {
            field: QColor(getattr(theme, field)).name() for field in THEME_COLOR_FIELDS
        }
        return ThemeSettings.select_theme(settings, CUSTOM_THEME_NAME)
