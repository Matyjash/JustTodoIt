"""Scalable monochrome icons; colors accept Qt names, hex RGB, or QColor."""

from functools import lru_cache
from pathlib import Path

from PyQt5.QtCore import QByteArray, Qt
from PyQt5.QtGui import QColor, QIcon, QPainter, QPixmap
from PyQt5.QtSvg import QSvgRenderer


# PyInstaller preserves this module's path relative to the bundle root.
_ICONS_DIR = Path(__file__).resolve().parents[2] / "data" / "icons"
ICON_RASTER_SIZES = (16, 18, 20, 24, 32, 36, 40, 48, 64)
ICON_CACHE_MAX_SIZE = 128
WORDMARK_HEIGHT = 18
WORDMARK_DEVICE_PIXEL_RATIO = 4
_ICON_FILES = {
    "settings": "settings.svg",
    "edit": "edit.svg",
    "open-link": "open-link.svg",
    "save": "save.svg",
    "check": "check.svg",
    "cross": "cross.svg",
    "delete": "delete.svg",
    "logo": "logo.svg",
    "visibility": "visibility.svg",
    "unfinished-filter": "unfinished-filter.svg",
}


def load_app_icon() -> QIcon:
    return QIcon(str(_ICONS_DIR / "app.ico"))


def load_wordmark(color: str | QColor) -> QPixmap:
    tint = QColor(color)
    if not tint.isValid():
        raise ValueError(f"Invalid wordmark color: {color!r}")
    svg = (_ICONS_DIR / "wordmark.svg").read_text(encoding="utf-8")
    svg = svg.replace("currentColor", tint.name())
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    bounds = renderer.viewBoxF()
    height = WORDMARK_HEIGHT * WORDMARK_DEVICE_PIXEL_RATIO
    width = round(height * bounds.width() / bounds.height())
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setOpacity(tint.alphaF())
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(WORDMARK_DEVICE_PIXEL_RATIO)
    return pixmap


def create_icon(name: str, color: str | QColor) -> QIcon:
    """Tint an icon, e.g. create_icon('edit', QColor(30, 120, 210))."""
    tint = QColor(color)
    if not tint.isValid():
        raise ValueError(f"Invalid icon color: {color!r}")
    return QIcon(_render_icon(name, tint.getRgbF()))


@lru_cache(maxsize=ICON_CACHE_MAX_SIZE)
def _render_icon(name: str, rgba: tuple[float, float, float, float]) -> QIcon:
    tint = QColor.fromRgbF(*rgba)
    svg = (_ICONS_DIR / _ICON_FILES[name]).read_text(encoding="utf-8")
    svg = svg.replace("currentColor", tint.name())
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    icon = QIcon()
    # Include larger rasters so Qt can select a sharp image on high-DPI screens.
    for size in ICON_RASTER_SIZES:
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setOpacity(tint.alphaF())
        renderer.render(painter)
        painter.end()
        icon.addPixmap(pixmap)
    return icon
