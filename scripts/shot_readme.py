"""Снимки для README: полное и компактное окно, состояния кнопки, мини-плашка."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QRectF, QSize, Qt, QTimer  # noqa: E402
from PySide6.QtGui import (  # noqa: E402
    QColor,
    QLinearGradient,
    QPainter,
    QPalette,
    QPixmap,
)
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from app.badge import MiniBadge  # noqa: E402
from app.dialogs import ModelsDialog  # noqa: E402
from app.i18n import set_language, tr  # noqa: E402
from app.recognizer import Recognizer  # noqa: E402
from app.style import MicButton, mic_icon  # noqa: E402
from app.ui import MODE_AUTO, STYLES, MainWindow  # noqa: E402

DOCS = ROOT / "docs"
CAPTION_COLOR = "#8b93a7"
STATES = (("idle", "status.ready"), ("listening", "status.listening"), ("recognizing", "status.recognizing"))


def make_app() -> QApplication:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    palette = QPalette()
    for role, color in (
        (QPalette.Window, "#14161c"),
        (QPalette.WindowText, "#e8eaed"),
        (QPalette.Base, "#14161c"),
        (QPalette.Text, "#e8eaed"),
        (QPalette.Button, "#1b1e26"),
        (QPalette.ButtonText, "#e8eaed"),
    ):
        palette.setColor(role, QColor(color))
    app.setPalette(palette)
    app.setStyleSheet(STYLES)
    return app


def pump(rounds: int = 4) -> None:
    for _ in range(rounds):
        app.processEvents()


def paint_backdrop(widget: QWidget, radius: float = 18.0) -> None:
    p = QPainter(widget)
    p.setRenderHint(QPainter.Antialiasing)
    rect = QRectF(widget.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
    body = QLinearGradient(rect.topLeft(), rect.bottomLeft())
    body.setColorAt(0.0, QColor("#2c3247"))
    body.setColorAt(0.55, QColor("#1c2130"))
    body.setColorAt(1.0, QColor("#0b0e14"))
    p.setPen(Qt.NoPen)
    p.setBrush(body)
    p.drawRoundedRect(rect, radius, radius)
    sheen = QLinearGradient(rect.topLeft(), rect.center())
    sheen.setColorAt(0.0, QColor(255, 255, 255, 34))
    sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
    p.setBrush(sheen)
    p.drawRoundedRect(rect, radius, radius)
    p.end()


def make_mic(state: str, size: int) -> MicButton:
    button = MicButton()
    button.setFixedSize(size, size)
    button.setProperty("state", state)
    button.setIcon(mic_icon(state, "#14161c" if state == "recognizing" else "#ffffff"))
    button.setIconSize(QSize(int(size * 0.44), int(size * 0.44)))
    return button


class StateStrip(QWidget):
    """Три состояния кнопки записи подряд."""

    def __init__(self) -> None:
        super().__init__()
        self.setFixedSize(392, 152)
        row = QHBoxLayout(self)
        row.setContentsMargins(20, 12, 20, 14)
        row.setSpacing(10)
        for state, key in STATES:
            column = QVBoxLayout()
            column.setSpacing(8)
            column.addStretch(1)
            column.addWidget(make_mic(state, 66), 0, Qt.AlignHCenter)
            label = QLabel(tr(key))
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet(f"color: {CAPTION_COLOR}; font-size: 10pt;")
            column.addWidget(label)
            column.addStretch(1)
            row.addLayout(column)

    def paintEvent(self, event) -> None:  # noqa: N802
        paint_backdrop(self)


class BadgeStrip(QWidget):
    """Мини-плашка в двух состояниях."""

    def __init__(self, pixmaps: list[QPixmap]) -> None:
        super().__init__()
        gap = 18
        width = sum(p.width() for p in pixmaps) + gap * (len(pixmaps) - 1) + 32
        height = max(p.height() for p in pixmaps) + 28
        self.setFixedSize(width, height)
        self._pixmaps = pixmaps
        self._gap = gap

    def paintEvent(self, event) -> None:  # noqa: N802
        paint_backdrop(self, radius=16)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        x = 16
        for pixmap in self._pixmaps:
            p.drawPixmap(x, (self.height() - pixmap.height()) // 2, pixmap)
            x += pixmap.width() + self._gap
        p.end()


app = make_app()
# Снимку не нужны загруженные движки — не тратим секунды на прогрев моделей.
Recognizer.preload = lambda self, shorts: None


def badge_pixmap(state: str, level: float) -> QPixmap:
    badge = MiniBadge()
    badge.set_state(state)
    badge.set_level(level)
    badge.adjustSize()
    return badge.grab()


def run() -> None:
    window = MainWindow()
    window.set_compact(False)
    while window.current_mode() != MODE_AUTO:
        window._cycle_mode()
    window._models_ready = True
    window.show()
    window.raise_()
    pump()

    window.set_status(tr("status.ready"))
    window._append_text("Афина, Алиса, скажи баланс карты Сбербанк.")
    window._append_text("Напоминание: завтра в 10 утра встреча по проекту.")
    window._on_level(0.0)
    pump()
    window.grab().save(str(DOCS / "screenshot.png"))

    window.set_compact(True)
    window.recorder._running = True
    window._apply_voice_state()
    window.set_status(tr("status.speaking"), "#8fb4ff")
    window._on_level(0.62)
    pump()
    window.grab().save(str(DOCS / "screenshot_compact.png"))
    window.recorder._running = False
    window._apply_voice_state()

    dialog = ModelsDialog()
    dialog.resize(716, 716)
    dialog.show()
    pump(8)
    dialog.grab().save(str(DOCS / "models_dialog.png"))
    dialog.close()

    strip = StateStrip()
    strip.show()
    pump()
    strip.grab().save(str(DOCS / "states.png"))
    strip.hide()

    badges = BadgeStrip(
        [badge_pixmap("listening", 0.55), badge_pixmap("recognizing", 0.7)]
    )
    badges.show()
    pump()
    badges.grab().save(str(DOCS / "badge.png"))
    badges.hide()

    # Английский интерфейс — те же окна, чтобы docs не расходились с текущей вёрсткой.
    set_language("en")
    dialog = ModelsDialog()
    dialog.resize(716, 716)
    dialog.show()
    pump(8)
    dialog.grab().save(str(DOCS / "models_dialog_en.png"))
    dialog.close()

    window.set_compact(False)
    window.retranslate()
    window.show()
    window.text.clear()
    window._append_text("Open the quarterly report and schedule a meeting.")
    window.set_status(tr("status.ready"))
    window._on_level(0.0)
    pump()
    window.grab().save(str(DOCS / "screenshot_en.png"))
    window.hide()
    set_language("ru")

    print("сохранено")
    QTimer.singleShot(0, app.quit)


QTimer.singleShot(600, run)
app.exec()
