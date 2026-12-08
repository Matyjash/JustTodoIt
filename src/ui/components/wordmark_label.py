from PyQt5.QtCore import QRectF, QSize, Qt
from PyQt5.QtGui import QPainter
from PyQt5.QtWidgets import QLabel


class WordmarkLabel(QLabel):
    """Display fixed lettering with smooth scaling at any screen pixel ratio."""

    def paintEvent(self, event) -> None:
        pixmap = self.pixmap()
        if pixmap is None or pixmap.isNull():
            return
        target = QRectF(pixmap.rect())
        target.setSize(target.size() / pixmap.devicePixelRatioF())
        target.moveCenter(QRectF(self.contentsRect()).center())
        screen_ratio = self.devicePixelRatioF()
        raster_size = QSize(
            round(target.width() * screen_ratio),
            round(target.height() * screen_ratio),
        )
        pixmap = pixmap.scaled(raster_size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.drawPixmap(target, pixmap, QRectF(pixmap.rect()))
