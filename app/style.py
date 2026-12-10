"""Общие элементы стиля: галочка чекбокса, читаемая на тёмном фоне."""

from __future__ import annotations

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QIcon,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PySide6.QtWidgets import QFrame, QPushButton

from . import paths

RESOURCES_DIR = paths.RESOURCES_DIR
_CHECK_PNG = RESOURCES_DIR / "check.png"


def ensure_check_icon() -> Path:
    """Рисует белую галочку для отмеченного чекбокса (32×32, с прозрачностью)."""
    RESOURCES_DIR.mkdir(parents=True, exist_ok=True)
    if _CHECK_PNG.is_file():
        return _CHECK_PNG
    image = QImage(32, 32, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor("#ffffff"), 3.6)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    painter.setPen(pen)
    painter.drawPolyline([QPointF(7, 16.5), QPointF(13, 22.5), QPointF(25, 9.5)])
    painter.end()
    image.save(str(_CHECK_PNG))
    return _CHECK_PNG


def _gear_pixmap(size: int, color: str) -> QPixmap:
    """Шестерёнка с 8 зубцами и отверстием в центре."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(color))

    cx = cy = size / 2
    outer = size * 0.46
    inner = size * 0.34
    points = []
    teeth = 8
    for i in range(teeth * 2):
        angle = math.radians(i * 180 / teeth - 90)
        radius = outer if i % 2 == 0 else inner
        points.append(QPointF(cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    p.drawPolygon(QPolygonF(points))

    # Отверстие в центре — прозрачное, чтобы шестерёнка не выглядела диском.
    p.setCompositionMode(QPainter.CompositionMode_Clear)
    hole = size * 0.17
    p.drawEllipse(QPointF(cx, cy), hole, hole)
    p.end()
    return pm


def gear_icon(color: str = "#c7cddb") -> QIcon:
    icon = QIcon()
    for size in (14, 16, 18, 20, 24, 32):
        icon.addPixmap(_gear_pixmap(size, color))
    return icon


def _glyph_pixmap(size: int, state: str, color: str) -> QPixmap:
    """Микрофон (готов), квадрат «стоп» (слушаю) или микрофон с точками (распознаю)."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(color))
    if state == "listening":
        side = size * 0.36
        x = (size - side) / 2
        p.drawRoundedRect(QRectF(x, x, side, side), side * 0.22, side * 0.22)
    elif state == "recognizing":
        # Микрофон чуть меньше и три точки под ним — «идёт распознавание».
        w, h = size * 0.20, size * 0.32
        x, y = (size - w) / 2, size * 0.12
        p.drawRoundedRect(QRectF(x, y, w, h), w / 2, w / 2)
        pen = QPen(QColor(color), max(1.0, size * 0.055))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(size * 0.28, size * 0.24, size * 0.44, size * 0.32), 180 * 16, 180 * 16)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(color))
        dot = max(1.2, size * 0.075)
        for slot in (-1, 0, 1):
            p.drawEllipse(QPointF(size / 2 + slot * size * 0.16, size * 0.78), dot, dot)
    else:
        w, h = size * 0.22, size * 0.40
        x, y = (size - w) / 2, size * 0.16
        p.drawRoundedRect(QRectF(x, y, w, h), w / 2, w / 2)
        pen = QPen(QColor(color), max(1.2, size * 0.07))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(size * 0.26, size * 0.30, size * 0.48, size * 0.40), 180 * 16, 180 * 16)
        p.drawLine(QPointF(size / 2, size * 0.70), QPointF(size / 2, size * 0.82))
    p.end()
    return pm


def mic_icon(state: str = "idle", color: str = "#ffffff") -> QIcon:
    icon = QIcon()
    for size in (16, 20, 24, 28, 32, 48, 64):
        icon.addPixmap(_glyph_pixmap(size, state, color))
    return icon


def rounded_pixmap(pixmap: QPixmap, radius: float) -> QPixmap:
    """Копия картинки со скруглёнными углами (прозрачное за пределами радиуса)."""
    result = QPixmap(pixmap.size())
    result.fill(Qt.transparent)
    p = QPainter(result)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, pixmap.width(), pixmap.height()), radius, radius)
    p.setClipPath(path)
    p.drawPixmap(0, 0, pixmap)
    p.end()
    return result


class GlossyCard(QFrame):
    """Карточка окна: объёмный градиент, светлая кромка и глянцевый блик сверху."""

    RADIUS = 18.0

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        body = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        body.setColorAt(0.0, QColor("#2c3247"))
        body.setColorAt(0.35, QColor("#1c2130"))
        body.setColorAt(1.0, QColor("#0b0e14"))
        p.setPen(Qt.NoPen)
        p.setBrush(body)
        p.drawRoundedRect(rect, self.RADIUS, self.RADIUS)

        # Блик по верхней кромке — «стеклянный» отблеск, тающий книзу.
        path = QPainterPath()
        path.addRoundedRect(rect, self.RADIUS, self.RADIUS)
        p.save()
        p.setClipPath(path)
        sheen = QLinearGradient(rect.topLeft(), QPointF(rect.left(), rect.top() + 96))
        sheen.setColorAt(0.0, QColor(255, 255, 255, 42))
        sheen.setColorAt(0.5, QColor(255, 255, 255, 12))
        sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.setBrush(sheen)
        p.drawRect(rect)
        # Мягкое свечение в верхнем левом углу.
        glow = QRadialGradient(
            QPointF(rect.left() + rect.width() * 0.25, rect.top() + rect.height() * 0.1),
            rect.width() * 0.6,
        )
        glow.setColorAt(0.0, QColor(120, 150, 255, 34))
        glow.setColorAt(1.0, QColor(120, 150, 255, 0))
        p.setBrush(glow)
        p.drawRect(rect)
        # Тёмная внутренняя кромка снизу — карточка «выпуклая».
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(0, 0, 0, 90), 2))
        p.drawRoundedRect(rect.adjusted(1, 1, -1, -1), self.RADIUS - 1, self.RADIUS - 1)
        p.restore()

        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 46), 1))
        p.drawRoundedRect(rect, self.RADIUS, self.RADIUS)
        # Яркая линия по верхней кромке — «стеклянный» срез.
        p.setPen(QPen(QColor(255, 255, 255, 96), 1.3))
        p.drawLine(
            QPointF(rect.left() + self.RADIUS, rect.top() + 1.2),
            QPointF(rect.right() - self.RADIUS, rect.top() + 1.2),
        )
        p.end()


class MicButton(QPushButton):
    """Круглая кнопка записи: объёмный градиент, блик и светлая кромка."""

    _COLORS = {
        "idle": ("#9bb0ff", "#5468d8", "#2f3d93"),
        "listening": ("#ffb0c0", "#e8475f", "#9e2038"),
        "recognizing": ("#ffe49b", "#e9b437", "#a9780f"),
    }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.setAttribute(Qt.WA_Hover, True)

    def enterEvent(self, event) -> None:  # noqa: N802
        super().enterEvent(event)
        self.update()

    def leaveEvent(self, event) -> None:  # noqa: N802
        super().leaveEvent(event)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        state = str(self.property("state") or "idle")
        top, mid, bottom = self._COLORS.get(state, self._COLORS["idle"])
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(2.5, 2.5, -2.5, -2.5)

        # Тёмное гало вокруг шара — кнопка «висит» над карточкой.
        halo = QRadialGradient(rect.center(), rect.width() * 0.58)
        halo.setColorAt(0.72, QColor(0, 0, 0, 110))
        halo.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(halo)
        p.drawEllipse(rect.center(), rect.width() * 0.58, rect.width() * 0.58)

        body = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        body.setColorAt(0.0, QColor(top))
        body.setColorAt(0.55, QColor(mid))
        body.setColorAt(1.0, QColor(bottom))
        p.setPen(Qt.NoPen)
        p.setBrush(body)
        p.drawEllipse(rect)

        clip = QPainterPath()
        clip.addEllipse(rect)
        p.save()
        p.setClipPath(clip)
        gloss = QLinearGradient(
            QPointF(rect.center().x(), rect.top()),
            QPointF(rect.center().x(), rect.center().y()),
        )
        gloss.setColorAt(0.0, QColor(255, 255, 255, 130))
        gloss.setColorAt(1.0, QColor(255, 255, 255, 8))
        p.setBrush(gloss)
        p.drawEllipse(
            QRectF(
                rect.left() + rect.width() * 0.15,
                rect.top() + rect.height() * 0.09,
                rect.width() * 0.70,
                rect.height() * 0.40,
            )
        )
        if self.underMouse():
            p.setBrush(QColor(255, 255, 255, 26))
            p.drawEllipse(rect)
        p.restore()

        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 80), 1.2))
        p.drawEllipse(rect)
        # Светлая кромка снизу — отражение, добавляет объём.
        p.setPen(QPen(QColor(255, 255, 255, 46), 1.4))
        p.drawArc(
            QRectF(rect.left() + rect.width() * 0.18, rect.top() + rect.height() * 0.55,
                   rect.width() * 0.64, rect.height() * 0.40),
            200 * 16,
            140 * 16,
        )

        icon = self.icon()
        if not icon.isNull():
            size = self.iconSize()
            icon.paint(
                p,
                QRectF(
                    rect.center().x() - size.width() / 2,
                    rect.center().y() - size.height() / 2,
                    size.width(),
                    size.height(),
                ).toRect(),
            )
        p.end()


def check_qss() -> str:
    """QSS для заметного индикатора чекбокса."""
    path = ensure_check_icon().as_posix()
    return f"""
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid rgba(255, 255, 255, 0.32);
    background: rgba(255, 255, 255, 0.05);
}}
QCheckBox::indicator:hover {{
    border-color: rgba(255, 255, 255, 0.55);
    background: rgba(255, 255, 255, 0.09);
}}
QCheckBox::indicator:checked {{
    background: #5b7cfa;
    border: 1px solid #5b7cfa;
    image: url("{path}");
}}
QCheckBox::indicator:checked:hover {{
    background: #6c8cff;
    border-color: #6c8cff;
}}
QCheckBox::indicator:disabled {{
    border-color: rgba(255, 255, 255, 0.16);
    background: transparent;
}}
QCheckBox::indicator:checked:disabled {{
    background: #3a4160;
    border-color: #3a4160;
}}
"""
