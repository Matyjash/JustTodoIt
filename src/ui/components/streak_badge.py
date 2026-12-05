from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontMetricsF, QPainter
from PyQt5.QtWidgets import QWidget

BADGE_COORDINATE_SIZE = 24
HORIZONTAL_PADDING = 3
TOP_PADDING = 3
BOTTOM_PADDING = 5
FONT_PIXEL_SIZE = 9
MIN_FONT_PIXEL_SIZE = 1


class StreakBadge(QWidget):
    """Draws a bottom-centered, fitted streak count using the inherited app font."""

    def __init__(self, streak: int, color: str, size: int, parent=None):
        super().__init__(parent)
        self.streak = streak
        self.color = QColor(color)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setStyleSheet("background: transparent;")
        self.setFixedSize(size, size)
        self.setToolTip(f"Daily streak: {streak}")
        self.setAccessibleName(f"Daily streak: {streak}")

    def paintEvent(self, event) -> None:
        text = str(self.streak)
        bounds = self._text_bounds()
        font = self._fitted_font(text, bounds)
        ink = QFontMetricsF(font).tightBoundingRect(text)
        origin = QPointF(bounds.center().x() - ink.center().x(), bounds.bottom() - ink.bottom())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.scale(self.width() / BADGE_COORDINATE_SIZE, self.height() / BADGE_COORDINATE_SIZE)
        painter.setPen(self.color)
        painter.setFont(font)
        painter.drawText(origin, text)
        painter.end()

    @staticmethod
    def _text_bounds() -> QRectF:
        return QRectF(
            HORIZONTAL_PADDING,
            TOP_PADDING,
            BADGE_COORDINATE_SIZE - 2 * HORIZONTAL_PADDING,
            BADGE_COORDINATE_SIZE - TOP_PADDING - BOTTOM_PADDING,
        )

    def _fitted_font(self, text: str, bounds: QRectF) -> QFont:
        font = QFont(self.font())
        font.setBold(True)
        for size in range(FONT_PIXEL_SIZE, MIN_FONT_PIXEL_SIZE - 1, -1):
            font.setPixelSize(size)
            metrics = QFontMetricsF(font)
            if metrics.horizontalAdvance(text) <= bounds.width() and metrics.tightBoundingRect(text).height() <= bounds.height():
                break
        return font
