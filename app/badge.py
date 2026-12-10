"""Мини-индикатор поверх всех окон: виден, когда окно свёрнуто в трей."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from .i18n import tr
from .win import make_noactivate

_STATE_COLOR = {"listening": "#ff8fa3", "recognizing": "#f5c451"}
_BAR_WEIGHT = (0.95, 0.55, 1.0, 0.7)


class LevelBars(QWidget):
    """Мини-эквалайзер: при записи столбики прыгают по громкости, при распознавании бегут волной."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(32, 24)
        self._level = 0.0
        self._phase = 0.0
        self._wave = False
        self._color = QColor(_STATE_COLOR["listening"])
        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)

    def set_level(self, value: float) -> None:
        self._level = max(0.0, min(1.0, float(value)))

    def set_state(self, state: str) -> None:
        self._wave = state == "recognizing"
        self._color = QColor(_STATE_COLOR.get(state, "#e8eaed"))
        self.update()

    def start(self) -> None:
        if not self._timer.isActive():
            self._timer.start()

    def stop(self) -> None:
        self._timer.stop()
        self._level = 0.0
        self.update()

    def _tick(self) -> None:
        self._phase += 0.22
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(self._color)
        gap = 3.0
        width = max(3.0, (self.width() - gap * (len(_BAR_WEIGHT) - 1)) / len(_BAR_WEIGHT))
        base = 4.0
        for index, weight in enumerate(_BAR_WEIGHT):
            if self._wave:
                factor = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(self._phase + index * 0.9))
            else:
                wobble = 0.18 * math.sin(self._phase * 1.7 + index * 1.3) * self._level
                factor = min(1.0, 0.12 + self._level * weight + wobble)
            height = base + (self.height() - base) * factor
            x = index * (width + gap)
            p.drawRoundedRect(
                QRectF(x, self.height() - height, width, height), width / 2, width / 2
            )
        p.end()


class MiniBadge(QWidget):
    """Маленькая плашка «Слушаю…» / «Распознаю…» по центру снизу."""

    def __init__(self) -> None:
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setFixedHeight(44)

        row = QHBoxLayout(self)
        row.setContentsMargins(14, 8, 18, 8)
        row.setSpacing(10)
        self._bars = LevelBars(self)
        self._text = QLabel()
        self._text.setStyleSheet("color: #e8eaed; font-size: 11pt; background: transparent;")
        row.addWidget(self._bars)
        row.addWidget(self._text)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        body = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        body.setColorAt(0.0, QColor(38, 44, 62, 242))
        body.setColorAt(1.0, QColor(12, 15, 21, 242))
        p.setPen(Qt.NoPen)
        p.setBrush(body)
        p.drawRoundedRect(rect, 16, 16)

        clip = QPainterPath()
        clip.addRoundedRect(rect, 16, 16)
        p.save()
        p.setClipPath(clip)
        sheen = QLinearGradient(rect.topLeft(), QPointF(rect.left(), rect.center().y()))
        sheen.setColorAt(0.0, QColor(255, 255, 255, 40))
        sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.setBrush(sheen)
        p.drawRect(rect)
        p.restore()

        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 52), 1))
        p.drawRoundedRect(rect, 16, 16)
        p.end()

    def set_state(self, state: str) -> None:
        self._bars.set_state(state)
        self._text.setText(
            tr("status.listening") if state == "listening" else tr("status.recognizing")
        )
        self.adjustSize()

    def set_level(self, value: float) -> None:
        self._bars.set_level(value)

    def show_bottom(self) -> None:
        self.adjustSize()
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.move(
            area.left() + (area.width() - self.width()) // 2,
            area.bottom() - self.height() - 48,
        )
        make_noactivate(int(self.winId()))
        self.show()
        self._bars.start()

    def hideEvent(self, event) -> None:  # noqa: N802
        self._bars.stop()
        super().hideEvent(event)
