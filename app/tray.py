"""Значок в системном трее: меню и смена иконки по состоянию записи."""

from __future__ import annotations

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from .i18n import tr
from .style import mic_icon

COLOR_IDLE = "#5b7cfa"
COLOR_LISTENING = "#ff5c7a"
COLOR_RECOGNIZING = "#f5c451"

_BACKGROUND = {
    "idle": COLOR_IDLE,
    "listening": COLOR_LISTENING,
    "recognizing": COLOR_RECOGNIZING,
}
_TOOLTIP = {
    "idle": "tray.tooltip.ready",
    "listening": "tray.tooltip.recording",
    "recognizing": "tray.tooltip.recognizing",
}


def _pixmap(size: int, state: str) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(_BACKGROUND.get(state, COLOR_IDLE)))
    p.drawEllipse(0.5, 0.5, size - 1, size - 1)

    # На жёлтом фоне белый глиф не читается — рисуем тёмным.
    glyph_color = "#14161c" if state == "recognizing" else "#ffffff"
    glyph = mic_icon(state, glyph_color).pixmap(int(size * 0.62), int(size * 0.62))
    p.drawPixmap((size - glyph.width()) // 2, (size - glyph.height()) // 2, glyph)
    p.end()
    return pm


def make_icon(state: str) -> QIcon:
    icon = QIcon()
    for size in (16, 20, 24, 32, 48, 64):
        icon.addPixmap(_pixmap(size, state))
    return icon


class Tray(QObject):
    toggle_window = Signal()
    toggle_recording = Signal()
    quit = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.available = QSystemTrayIcon.isSystemTrayAvailable()
        self._state = "idle"
        self._recording = False
        self._window_visible = True
        self._icon = QSystemTrayIcon(make_icon("idle"), self)

        menu = QMenu()
        self.show_action = QAction(tr("tray.hide"))
        self.record_action = QAction(tr("tray.start"))
        self.quit_action = QAction(tr("tray.quit"))
        menu.addAction(self.show_action)
        menu.addAction(self.record_action)
        menu.addSeparator()
        menu.addAction(self.quit_action)
        self._icon.setContextMenu(menu)

        self.show_action.triggered.connect(self.toggle_window)
        self.record_action.triggered.connect(self.toggle_recording)
        self.quit_action.triggered.connect(self.quit)
        self._icon.activated.connect(self._on_activated)

        if self.available:
            self._icon.show()
        self.set_state("idle", recording=False)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.toggle_window.emit()

    def set_state(self, state: str, recording: bool | None = None) -> None:
        """Иконка и подсказка: готов / слушаю / распознаю."""
        if recording is not None:
            self._recording = recording
        self._state = state
        self._icon.setIcon(make_icon(state))
        self._icon.setToolTip(tr(_TOOLTIP.get(state, _TOOLTIP["idle"])))
        self.record_action.setText(tr("tray.stop") if self._recording else tr("tray.start"))

    def set_window_visible(self, visible: bool) -> None:
        self._window_visible = visible
        self.show_action.setText(tr("tray.hide") if visible else tr("tray.show"))

    def retranslate(self) -> None:
        self.set_state(self._state)
        self.set_window_visible(self._window_visible)
        self.quit_action.setText(tr("tray.quit"))

    def notify(self, message: str) -> None:
        if self.available:
            self._icon.showMessage("TalkText", message, QSystemTrayIcon.Information, 2500)

    def hide(self) -> None:
        self._icon.hide()
