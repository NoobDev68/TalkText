"""Плавающее окно диктовки: компактный и полный режимы."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QWidgetAction,
)

from . import models, paths
from .i18n import current_language, set_language, tr
from .settings import app_settings
from .audio import Recorder
from .dialogs import ModelsDialog
from .engines import Engines
from .hotkeys import GlobalHotkey, HotkeySpec
from .recognizer import MODE_AUTO, MODE_EN, MODE_RU, Recognizer
from .badge import MiniBadge
from .style import GlossyCard, MicButton, check_qss, gear_icon, mic_icon, rounded_pixmap
from .tray import Tray
from .win import insert_text, make_noactivate

MODE_CYCLE = [MODE_AUTO, MODE_RU, MODE_EN]
MODE_KEYS = {
    MODE_AUTO: "mode.auto",
    MODE_RU: "mode.ru",
    MODE_EN: "mode.en",
}

# Порядок движков в меню выбора.
ENGINE_ORDER = [
    "gigaam",
    "parakeet_ultra",
    "parakeet_v3",
    "canary_1b_v2",
    "whisper_ru",
    "whisper_turbo",
    "whisper_small",
    "whisper_base",
    "gigaam_ml",
]

COMPACT_SIZE = (216, 252)
# Подобрано по фактическим подписям: «Авто · Multilingual» и «Авто · Podlodka»
# влезают целиком, ничего не обрезается. Меньше окно сделать нельзя.
FULL_SIZE = (650, 410)
MIN_FULL_SIZE = FULL_SIZE

# Вокруг окна прозрачная тень: карточка меньше окна на эту величину с каждой стороны.
SHADOW = 24

STYLES = """
#card { background: transparent; border: none; }
QLabel#title { color: #eef1f7; font-size: 10pt; font-weight: 600; }
QLabel#status { color: #93a0b8; font-size: 9pt; }
QLabel#statusCompact { color: #93a0b8; font-size: 8.5pt; }
QLabel#hotkeyHint { color: #a4aec4; font-size: 9pt; }
QPushButton#close, QPushButton#tool {
    color: #d3d9e6;
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-top: 1px solid rgba(255, 255, 255, 0.30);
    border-bottom: 1px solid rgba(0, 0, 0, 0.40);
    border-radius: 8px;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 0.20), stop:0.5 rgba(255, 255, 255, 0.07),
        stop:1 rgba(255, 255, 255, 0.03));
}
QPushButton#close { font-size: 10.5pt; padding: 0; }
QPushButton#tool { font-size: 10pt; padding: 0; }
QPushButton#close:hover, QPushButton#tool:hover {
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.32);
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 0.30), stop:1 rgba(255, 255, 255, 0.08));
}
QPushButton#close:hover {
    color: #ffb3c1;
    border-color: rgba(255, 92, 122, 0.55);
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 92, 122, 0.38), stop:1 rgba(255, 92, 122, 0.14));
}
QPushButton#close:pressed, QPushButton#tool:pressed { background: rgba(255, 255, 255, 0.05); }
QPushButton#engine, QPushButton#engineCompact {
    color: #e6eaf3;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-top: 1px solid rgba(255, 255, 255, 0.28);
    border-bottom: 1px solid rgba(0, 0, 0, 0.38);
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 0.14), stop:1 rgba(255, 255, 255, 0.03));
    border-radius: 8px; padding: 4px 12px; font-size: 8.5pt;
}
QPushButton#engineCompact { border-radius: 7px; padding: 3px 8px; font-size: 8pt; }
QPushButton#engine:hover, QPushButton#engineCompact:hover {
    color: #ffffff;
    border-color: rgba(143, 180, 255, 0.65);
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(143, 180, 255, 0.30), stop:1 rgba(143, 180, 255, 0.10));
}
QPushButton#engine:focus { border-color: rgba(143, 180, 255, 0.7); }
QPushButton#engine:pressed, QPushButton#engineCompact:pressed {
    background: rgba(143, 180, 255, 0.16);
}
QPushButton.small {
    color: #d3d9e6;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-top: 1px solid rgba(255, 255, 255, 0.26);
    border-bottom: 1px solid rgba(0, 0, 0, 0.38);
    border-radius: 7px; padding: 4px 11px; font-size: 8.5pt;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 0.14), stop:1 rgba(255, 255, 255, 0.03));
}
QPushButton.small:hover {
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.28);
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 0.24), stop:1 rgba(255, 255, 255, 0.06));
}
QPushButton.small:pressed { background: rgba(255, 255, 255, 0.05); }
QCheckBox { color: #a4aec4; font-size: 8.5pt; spacing: 6px; }
QCheckBox:disabled { color: #5c6373; }
QTextEdit {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(2, 4, 7, 0.72), stop:0.18 rgba(8, 11, 16, 0.55),
        stop:1 rgba(12, 15, 22, 0.42));
    border: 1px solid rgba(0, 0, 0, 0.55);
    border-radius: 10px;
    padding: 8px 10px;
    color: #e3e7ef;
    font-size: 10.5pt;
    selection-background-color: #3d55a8;
}
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px 0; }
QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.22); border-radius: 4px; min-height: 28px;
}
QScrollBar::handle:vertical:hover { background: rgba(255, 255, 255, 0.34); }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QMenu {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #232838, stop:1 #161a22);
    color: #e8eaed;
    border: 1px solid rgba(255, 255, 255, 0.12); padding: 5px;
    border-radius: 10px;
}
QMenu::item { padding: 5px 16px; border-radius: 6px; }
QMenu::item:selected {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(143, 180, 255, 0.28), stop:1 rgba(143, 180, 255, 0.10));
}
QMenu::separator { height: 1px; background: rgba(255, 255, 255, 0.10); margin: 4px 8px; }
""" + check_qss()


class LevelBar(QWidget):
    """Тонкая полоска громкости."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._value = 0.0
        self.setFixedHeight(4)

    def set_value(self, value: float) -> None:
        self._value = max(0.0, min(1.0, value))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 16))
        p.drawRoundedRect(rect, 2, 2)
        if self._value > 0.005:
            w = max(3, int(rect.width() * self._value))
            p.setBrush(QColor("#5b7cfa"))
            p.drawRoundedRect(0, 0, w, rect.height(), 2, 2)


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("TalkText")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setMinimumSize(300, 100)

        self.settings = app_settings()
        set_language(str(self.settings.value("language", "ru")))
        self.engines = Engines()
        self.recognizer = Recognizer(self.engines)
        self.recorder = Recorder()
        self.hotkey = GlobalHotkey(HotkeySpec.from_json(self.settings.value("hotkey")))
        self.tray = Tray(self)
        self.badge = MiniBadge()
        self._drag_pos: QPoint | None = None
        self._models_ready = False
        self._processing = 0
        self._last_lang = ""
        self._quit_requested = False
        self._tray_hint_shown = False
        self._compact = self.settings.value("compact", True, type=bool)
        self._mode_index = min(int(self.settings.value("mode", 0)), len(MODE_CYCLE) - 1)
        self._engine_key = str(self.settings.value("engine", ""))
        self._last_engine = ""  # движок, который сработал последним в режиме «Авто»
        stored_size = self.settings.value("size")
        self._full_size = (
            QSize(stored_size) if isinstance(stored_size, QSize) and not stored_size.isEmpty()
            else QSize(*FULL_SIZE)
        )
        self._resize_edges_set: set[str] = set()
        self._resize_start = QPoint()
        self._resize_geometry = QRect()
        self.setMouseTracking(True)

        self._build_ui()
        self._connect()
        self._restore_state()
        self.hotkey.start()
        self._reload_engines()
        make_noactivate(int(self.winId()))
        QTimer.singleShot(400, self._check_first_run)

    # --- построение интерфейса -------------------------------------------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)

        self.card = GlossyCard(self)
        self.card.setObjectName("card")
        shadow = QGraphicsDropShadowEffect(self.card)
        shadow.setBlurRadius(34)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 200))
        self.card.setGraphicsEffect(shadow)
        outer.addWidget(self.card)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(0, 0, 0, 0)

        self.stack = QStackedWidget()
        card_layout.addWidget(self.stack)
        self.stack.addWidget(self._build_full_page())
        self.stack.addWidget(self._build_compact_page())

    def _build_full_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 12, 16, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)
        # Кнопка записи живёт в шапке слева — она поднята наверх, а не висит отдельным рядом.
        self.mic = MicButton()
        self.mic.setObjectName("micBig")
        self.mic.setFixedSize(66, 66)
        self.mic.setIcon(mic_icon())
        self.mic.setIconSize(QSize(29, 29))
        self.mic.setCursor(Qt.PointingHandCursor)
        self.mic.setProperty("state", "idle")
        header.addWidget(self.mic, 0, Qt.AlignVCenter)
        header.addStretch(1)

        logo = QLabel()
        logo_pixmap = QPixmap(str(paths.resource("logo_wordmark.png")))
        if not logo_pixmap.isNull():
            scaled = logo_pixmap.scaledToHeight(56, Qt.SmoothTransformation)
            logo.setPixmap(rounded_pixmap(scaled, 12))
        logo.setAlignment(Qt.AlignCenter)
        header.addWidget(logo, 0, Qt.AlignCenter)
        header.addStretch(1)

        button_size = 30
        button_gap = 6
        header.setSpacing(button_gap)
        self.settings_btn = QPushButton()
        self.settings_btn.setObjectName("tool")
        self.settings_btn.setFixedSize(button_size, button_size)
        self.settings_btn.setIcon(gear_icon())
        self.settings_btn.setIconSize(QSize(18, 18))
        self.settings_btn.setToolTip(tr("btn.settings.tip"))
        self.language_btn = QPushButton("RU" if current_language() == "en" else "EN")
        self.language_btn.setObjectName("tool")
        self.language_btn.setFixedSize(button_size, button_size)
        self.language_btn.setCursor(Qt.PointingHandCursor)
        self.language_btn.setToolTip(tr("btn.language.tip"))
        self.language_btn.clicked.connect(self._toggle_language)
        self.compact_btn = QPushButton("⤡")
        self.compact_btn.setObjectName("tool")
        self.compact_btn.setFixedSize(button_size, button_size)
        self.compact_btn.setToolTip(tr("btn.compact.tip"))
        self.minimize_btn = QPushButton("—")
        self.minimize_btn.setObjectName("tool")
        self.minimize_btn.setFixedSize(button_size, button_size)
        self.minimize_btn.setToolTip(tr("btn.minimize.tip"))
        close_btn = QPushButton("✕")
        close_btn.setObjectName("close")
        close_btn.setFixedSize(button_size, button_size)
        close_btn.setToolTip(tr("btn.close.tip"))
        header.addWidget(self.language_btn)
        header.addWidget(self.settings_btn)
        header.addWidget(self.compact_btn)
        header.addWidget(self.minimize_btn)
        header.addWidget(close_btn)
        layout.addLayout(header)

        status_row = QHBoxLayout()
        status_row.setSpacing(12)
        self.status = QLabel("Готов")
        self.status.setObjectName("status")
        status_row.addWidget(self.status)
        self.level = LevelBar()
        status_row.addWidget(self.level, 1)
        layout.addLayout(status_row)

        self.text = QTextEdit()
        self.text.setObjectName("text")
        self.text.setReadOnly(True)
        self.text.setPlaceholderText(tr("placeholder", hotkey=self.hotkey.spec.label()))
        layout.addWidget(self.text, 1)

        footer = QHBoxLayout()
        footer.setSpacing(4)
        self.copy_btn = QPushButton(tr("btn.copy"))
        self.copy_btn.setProperty("class", "small")
        self.clear_btn = QPushButton(tr("btn.clear"))
        self.clear_btn.setProperty("class", "small")
        self.autoclear_check = QCheckBox(tr("btn.autoclear"))
        self.autoclear_check.setToolTip(tr("btn.autoclear.tip"))
        self.autoclear_check.setChecked(self.settings.value("clear_on_start", False, type=bool))
        self.autoclear_check.toggled.connect(self._on_autoclear)
        self.lang_btn = QPushButton()
        self.lang_btn.setObjectName("engine")
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setToolTip(tr("btn.lang.tip"))
        self.engine_btn = QPushButton()
        self.engine_btn.setObjectName("engine")
        self.engine_btn.setCursor(Qt.PointingHandCursor)
        self.engine_btn.setToolTip(tr("btn.engine.tip"))
        self.insert_check = QCheckBox(tr("btn.insert"))
        self.insert_check.setToolTip(tr("btn.insert.tip"))
        footer.addWidget(self.copy_btn)
        footer.addWidget(self.clear_btn)
        footer.addWidget(self.autoclear_check)
        footer.addStretch(1)
        footer.addWidget(self.lang_btn)
        footer.addWidget(self.engine_btn)
        footer.addWidget(self.insert_check)
        layout.addLayout(footer)

        self.credits = QLabel(tr("credits"))
        self.credits.setStyleSheet("color: #8b93a7; font-size: 9.5pt;")
        self.credits.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.credits)

        close_btn.clicked.connect(self._quit)
        return page

    def _build_compact_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 8, 14, 12)
        layout.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(4)
        self.settings_btn_c = QPushButton()
        self.settings_btn_c.setObjectName("tool")
        self.settings_btn_c.setFixedSize(24, 24)
        self.settings_btn_c.setIcon(gear_icon())
        self.settings_btn_c.setIconSize(QSize(14, 14))
        self.settings_btn_c.setToolTip(tr("btn.settings.tip"))
        self.expand_btn = QPushButton("⤢")
        self.expand_btn.setObjectName("tool")
        self.expand_btn.setFixedSize(24, 24)
        self.expand_btn.setToolTip(tr("btn.expand.tip"))
        self.minimize_btn_c = QPushButton("—")
        self.minimize_btn_c.setObjectName("tool")
        self.minimize_btn_c.setFixedSize(24, 24)
        self.minimize_btn_c.setToolTip(tr("btn.minimize.tip"))
        close_btn = QPushButton("✕")
        close_btn.setObjectName("close")
        close_btn.setFixedSize(24, 24)
        close_btn.setToolTip(tr("btn.close.tip"))
        top.addWidget(self.settings_btn_c)
        top.addWidget(self.expand_btn)
        top.addStretch(1)
        top.addWidget(self.minimize_btn_c)
        top.addWidget(close_btn)
        layout.addLayout(top)

        layout.addStretch(1)
        self.mic_compact = MicButton()
        self.mic_compact.setObjectName("mic")
        self.mic_compact.setFixedSize(52, 52)
        self.mic_compact.setIcon(mic_icon())
        self.mic_compact.setIconSize(QSize(22, 22))
        self.mic_compact.setCursor(Qt.PointingHandCursor)
        self.mic_compact.setProperty("state", "idle")
        layout.addWidget(self.mic_compact, 0, Qt.AlignHCenter)
        layout.addSpacing(2)

        self.hotkey_hint = QLabel(self.hotkey.spec.label())
        self.hotkey_hint.setObjectName("hotkeyHint")
        self.hotkey_hint.setAlignment(Qt.AlignCenter)
        self.hotkey_hint.setToolTip(tr("hotkey.tip"))
        layout.addWidget(self.hotkey_hint)

        self.status_compact = QLabel("Готов")
        self.status_compact.setObjectName("statusCompact")
        self.status_compact.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_compact)

        self.level_compact = LevelBar()
        self.level_compact.setFixedWidth(118)
        layout.addWidget(self.level_compact, 0, Qt.AlignHCenter)
        layout.addStretch(1)

        self.engine_btn_compact = QPushButton()
        self.engine_btn_compact.setObjectName("engineCompact")
        self.engine_btn_compact.setCursor(Qt.PointingHandCursor)
        self.engine_btn_compact.setToolTip(tr("btn.engine.tip"))
        self.engine_btn_compact.setMinimumHeight(28)
        layout.addWidget(self.engine_btn_compact)

        close_btn.clicked.connect(self._quit)
        return page

    def _connect(self) -> None:
        for button in (self.mic, self.mic_compact):
            button.clicked.connect(self.toggle_recording)
        self.hotkey.activated.connect(self.toggle_recording)
        self.hotkey.failed.connect(lambda msg: self.set_status(msg, "#ff8fa3"))
        self.copy_btn.clicked.connect(self._copy_all)
        self.clear_btn.clicked.connect(self._clear)
        self.lang_btn.clicked.connect(
            lambda _=False, b=self.lang_btn: self._open_menu(b, languages=True, engines=False)
        )
        self.engine_btn.clicked.connect(
            lambda _=False, b=self.engine_btn: self._open_menu(b, languages=False, engines=True)
        )
        self.engine_btn_compact.clicked.connect(
            lambda _=False, b=self.engine_btn_compact: self._open_menu(b, languages=True, engines=True)
        )
        for button in (self.settings_btn, self.settings_btn_c):
            button.clicked.connect(self._open_settings)
        self.compact_btn.clicked.connect(lambda: self.set_compact(True))
        self.expand_btn.clicked.connect(lambda: self.set_compact(False))
        for button in (self.minimize_btn, self.minimize_btn_c):
            button.clicked.connect(self._minimize_to_tray)
        self.tray.toggle_window.connect(self._toggle_window)
        self.tray.toggle_recording.connect(self.toggle_recording)
        self.tray.quit.connect(self._quit)
        self.recorder.segment_ready.connect(self._on_segment)
        self.recorder.level_changed.connect(self._on_level)
        self.recorder.speaking_changed.connect(self._on_speaking)
        self.recorder.error.connect(self._on_error)
        self.recognizer.results.connect(self._on_results)
        self.recognizer.ready.connect(self._on_models_ready)
        self.recognizer.error.connect(self._on_error)
        self.recognizer.language.connect(self._on_language)

    def _restore_state(self) -> None:
        self.insert_check.setChecked(self.settings.value("insert", True, type=bool))
        # Сохранённый движок мог быть удалён — тогда возвращаемся к авто.
        if self._engine_key and self._engine_key not in models.available_engines():
            self._engine_key = ""
        self._apply_compact(self._compact, save=False)
        # Стартуем в правом нижнем углу рабочей области — над часами, не закрывая панель задач.
        # Вокруг окна есть прозрачная тень (24 px), поэтому окно сдвигаем на её ширину:
        # карточка ложится впритык к краю, а тень справа и снизу обрезается экраном.
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.move(
            area.right() - self.width() + SHADOW + 1,
            area.bottom() - self.height() + SHADOW + 1,
        )
        self._update_mode_label()

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        make_noactivate(int(self.winId()))
        self.tray.set_window_visible(True)
        self.badge.hide()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        self.tray.set_window_visible(False)
        self._update_badge()

    # --- окно и трей -----------------------------------------------------------

    def set_compact(self, compact: bool) -> None:
        if compact == self._compact:
            return
        self._apply_compact(compact, save=True)

    def _apply_compact(self, compact: bool, *, save: bool) -> None:
        # Окно стоит в правом нижнем углу, поэтому при смене режима держим этот
        # угол на месте: полно́е окно растёт вверх и влево, а не уезжает за экран.
        before = self.geometry()
        self._compact = compact
        self.stack.setCurrentIndex(1 if compact else 0)
        if compact:
            self.setMinimumSize(*COMPACT_SIZE)
            self.setMaximumSize(COMPACT_SIZE[0], COMPACT_SIZE[1])
            self.resize(*COMPACT_SIZE)
        else:
            self.setMinimumSize(*FULL_SIZE)
            self.setMaximumSize(16777215, 16777215)
            self.resize(self._full_size.expandedTo(QSize(*FULL_SIZE)))
        self.move(before.right() - self.width() + 1, before.bottom() - self.height() + 1)
        self._clamp_to_screen()
        if save:
            self.settings.setValue("compact", compact)

    def _clamp_to_screen(self) -> None:
        screen = QGuiApplication.screenAt(self.frameGeometry().center())
        if screen is None:
            screen = QGuiApplication.primaryScreen()
        area = screen.availableGeometry()
        # Тень может свисать за рабочую область: важно, чтобы карточка осталась внутри.
        # Границы те же, что при стартовой установке окна в угол.
        x = min(
            max(self.x(), area.left() - SHADOW),
            area.right() - self.width() + SHADOW + 1,
        )
        y = min(
            max(self.y(), area.top() - SHADOW),
            area.bottom() - self.height() + SHADOW + 1,
        )
        self.move(x, y)

    def _toggle_language(self) -> None:
        lang = "en" if current_language() == "ru" else "ru"
        set_language(lang)
        self.settings.setValue("language", lang)
        self.retranslate()

    def retranslate(self) -> None:
        self.settings_btn.setToolTip(tr("btn.settings.tip"))
        self.language_btn.setText("RU" if current_language() == "en" else "EN")
        self.language_btn.setToolTip(tr("btn.language.tip"))
        self.compact_btn.setToolTip(tr("btn.compact.tip"))
        self.minimize_btn.setToolTip(tr("btn.minimize.tip"))
        self.settings_btn_c.setToolTip(tr("btn.settings.tip"))
        self.expand_btn.setToolTip(tr("btn.expand.tip"))
        self.minimize_btn_c.setToolTip(tr("btn.minimize.tip"))
        self.hotkey_hint.setToolTip(tr("hotkey.tip"))
        self.copy_btn.setText(tr("btn.copy"))
        self.clear_btn.setText(tr("btn.clear"))
        self.autoclear_check.setText(tr("btn.autoclear"))
        self.autoclear_check.setToolTip(tr("btn.autoclear.tip"))
        self.insert_check.setText(tr("btn.insert"))
        self.insert_check.setToolTip(tr("btn.insert.tip"))
        self.text.setPlaceholderText(tr("placeholder", hotkey=self.hotkey.spec.label()))
        self.credits.setText(tr("credits"))
        self._update_mode_label()
        self.tray.retranslate()
        self._update_badge()
        if not self.recorder.running and not self._processing:
            self.set_status(tr("status.ready"))
        else:
            self.set_status(tr("status.listening"))

    def _toggle_window(self) -> None:
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()

    def _minimize_to_tray(self) -> None:
        self.hide()
        if not self._tray_hint_shown:
            self._tray_hint_shown = True
            self.tray.notify("Свёрнуто в трей. Клик по значку — вернуть окно.")

    def _quit(self) -> None:
        self._quit_requested = True
        self._save_state()
        self.hotkey.stop()
        self.recorder.stop()
        self.badge.hide()
        self.tray.hide()
        QApplication.quit()

    def _save_state(self) -> None:
        if not self._compact:
            self._full_size = self.size()
        self.settings.setValue("size", self._full_size)
        self.settings.setValue("insert", self.insert_check.isChecked())
        self.settings.setValue("mode", self._mode_index)

    # --- язык и режим ----------------------------------------------------------

    def current_mode(self) -> str:
        return MODE_CYCLE[self._mode_index]

    def current_engine(self) -> str:
        """Выбранный движок; пустая строка — автоматический выбор по языку."""
        return self._engine_key

    def _set_mode(self, mode: str) -> None:
        self._mode_index = MODE_CYCLE.index(mode)
        self.settings.setValue("mode", self._mode_index)
        self._update_mode_label()
        self.recognizer.preload(self._preload_for_mode())
        if self.current_mode() == MODE_EN and not (
            {"whisper_turbo", "whisper_small", "whisper_base"} & models.available_engines()
        ):
            self.set_status(tr("status.need_english"), "#ffd27a")

    def _set_engine(self, key: str) -> None:
        self._engine_key = key
        self.settings.setValue("engine", key)
        self._update_mode_label()
        self.recognizer.preload(self._preload_for_mode())

    def _open_menu(self, button, *, languages: bool, engines: bool) -> None:
        """Меню кнопки: в полном окне кнопки раздельные, в компактном — общее меню."""
        menu = QMenu(self)
        menu.setToolTipsVisible(True)
        if languages and engines:
            self._add_section(menu, "menu.language")
            self._fill_languages(menu)
            menu.addSeparator()
            self._add_section(menu, "menu.engine")
            self._fill_engines(menu)
        elif languages:
            self._add_section(menu, "menu.language")
            self._fill_languages(menu)
        else:
            self._add_section(menu, "menu.engine")
            self._fill_engines(menu)

        # Окно живёт в правом нижнем углу — меню раскрываем вверх, чтобы не ушло за экран.
        point = button.mapToGlobal(QPoint(0, 0))
        menu.exec(QPoint(point.x(), point.y() - menu.sizeHint().height()))

    @staticmethod
    def _add_section(menu, key: str) -> None:
        """Заголовок группы: по центру и полужирным, нажимать его нельзя."""
        label = QLabel(tr(key))
        label.setAlignment(Qt.AlignCenter)
        # Фиксированная высота нужна, иначе первый такой виджет в меню схлопывается.
        label.setFixedHeight(20)
        label.setStyleSheet(
            "color: #8b93a7; font-size: 8.5pt; font-weight: 600; background: transparent;"
        )
        action = QWidgetAction(menu)
        action.setDefaultWidget(label)
        action.setEnabled(False)
        menu.addAction(action)

    def _fill_languages(self, menu) -> None:
        for mode in MODE_CYCLE:
            action = menu.addAction(tr(MODE_KEYS[mode]))
            action.setCheckable(True)
            action.setChecked(mode == self.current_mode())
            action.setToolTip(tr(f"{MODE_KEYS[mode]}.tip"))
            action.triggered.connect(lambda _=False, m=mode: self._set_mode(m))

    def _fill_engines(self, menu) -> None:
        available = models.available_engines()
        action = menu.addAction(tr("engine.auto"))
        action.setCheckable(True)
        action.setChecked(not self._engine_key)
        action.setToolTip(tr("engine.auto.tip"))
        action.triggered.connect(lambda: self._set_engine(""))
        for key in ENGINE_ORDER:
            if key not in available:
                continue
            action = menu.addAction(tr(f"engine.{key}"))
            action.setCheckable(True)
            action.setChecked(key == self._engine_key)
            action.setToolTip(tr(f"engine.{key}.tip"))
            action.triggered.connect(lambda _=False, k=key: self._set_engine(k))

    def _preload_for_mode(self) -> list[str]:
        available = models.available_engines()
        if self._engine_key:
            return [self._engine_key] if self._engine_key in available else []
        mode = self.current_mode()
        if mode == MODE_RU:
            order = ["gigaam", "whisper_ru", "gigaam_ml", "whisper_turbo", "whisper_small", "whisper_base"]
        elif mode == MODE_EN:
            order = ["whisper_turbo", "whisper_ru", "whisper_small", "whisper_base", "gigaam_ml"]
        else:
            order = ["whisper_turbo", "whisper_ru", "gigaam", "whisper_small", "whisper_base", "gigaam_ml"]
        return [key for key in order if key in available]

    def _update_mode_label(self) -> None:
        # Полное окно: отдельная кнопка языка и отдельная кнопка движка.
        self.lang_btn.setText(tr(MODE_KEYS[self.current_mode()]))
        self.lang_btn.setToolTip(tr("btn.lang.tip"))
        if self._engine_key:
            # На кнопке — короткое имя, полное — в подсказке: длинные названия
            # вроде «Whisper turbo RU (Podlodka)» обрезались в подвале.
            engine_text = tr(f"engine.{self._engine_key}.short")
        elif self._last_engine:
            # В «Авто» показываем, кого выбрала маршрутизация в прошлый раз.
            engine_text = f"{tr('engine.auto.short')} · {tr(f'engine.{self._last_engine}.short')}"
        else:
            engine_text = tr("engine.auto.short")
        self.engine_btn.setText(engine_text)
        tip = tr("btn.engine.tip")
        if self._engine_key:
            tip = f"{tr(f'engine.{self._engine_key}')} · {tip}"
        self.engine_btn.setToolTip(tip)

        # Компактное окно: одна кнопка, на ней язык, движок — в подсказке и меню.
        self.engine_btn_compact.setText(tr(MODE_KEYS[self.current_mode()]))
        tip = tr("btn.picker.tip")
        if self._engine_key:
            tip = f"{tip} · {tr(f'engine.{self._engine_key}')}"
        elif self._last_engine:
            short = tr(f"engine.{self._last_engine}.short")
            tip = f"{tip} · {tr('engine.auto.short')}: {short}"
        self.engine_btn_compact.setToolTip(tip)

    def _on_language(self, lang: str) -> None:
        self._last_lang = lang

    # --- запись ----------------------------------------------------------------

    def toggle_recording(self) -> None:
        if self.recorder.running:
            self.recorder.stop()
            if not self._processing and self._models_ready:
                self.set_status(tr("status.ready"))
            self._on_level(0.0)
            self._apply_voice_state()
            return
        self.recorder.start()
        if not self.recorder.running:
            return
        # Автоочистка: каждая новая диктовка начинается с чистого окна.
        if self.settings.value("clear_on_start", False, type=bool):
            self.text.clear()
        self.set_status(tr("status.listening"), "#c9d2ff")
        self._apply_voice_state()

    def _voice_state(self) -> str:
        """Готов / слушаю / распознаю — по записи и очереди распознавания."""
        if self._processing > 0:
            return "recognizing"
        return "listening" if self.recorder.running else "idle"

    def _apply_voice_state(self) -> None:
        state = self._voice_state()
        for button, size in ((self.mic, 26), (self.mic_compact, 22)):
            # На жёлтом фоне кнопки белый глиф теряется — рисуем тёмным.
            glyph_color = "#14161c" if state == "recognizing" else "#ffffff"
            button.setIcon(mic_icon(state, glyph_color))
            button.setIconSize(QSize(size, size))
            button.setProperty("state", state)
            self._repolish(button)
        self.tray.set_state(state, recording=self.recorder.running)
        self._update_badge(state)

    def _update_badge(self, state: str | None = None) -> None:
        """Плашка «Слушаю…»/«Распознаю…», когда окно свёрнуто в трей."""
        state = state or self._voice_state()
        if state == "idle" or self.isVisible():
            self.badge.hide()
            return
        self.badge.set_state(state)
        if not self.badge.isVisible():
            self.badge.show_bottom()

    def _on_level(self, value: float) -> None:
        self.level.set_value(value)
        self.level_compact.set_value(value)
        self.badge.set_level(value)

    def _on_speaking(self, speaking: bool) -> None:
        if not self.recorder.running:
            return
        if speaking:
            self.set_status(tr("status.speaking"), "#8fb4ff")
        else:
            self.set_status(tr("status.listening"), "#c9d2ff")

    def _on_segment(self, audio) -> None:
        self._processing += 1
        self.set_status(tr("status.recognizing"), "#ffd27a")
        self._apply_voice_state()
        self.recognizer.submit(audio, self.current_mode(), self._engine_key)

    # --- результаты -------------------------------------------------------------

    def _on_autoclear(self, enabled: bool) -> None:
        self.settings.setValue("clear_on_start", enabled)

    def _on_results(self, results) -> None:
        self._processing = max(0, self._processing - 1)
        lang_suffix = f" · {self._last_lang.upper()}" if self._last_lang else ""
        if not self._models_ready:
            self.set_status(tr("status.loading"), "#ffd27a")
        elif self.recorder.running:
            self.set_status(tr("status.listening"), "#c9d2ff")
        else:
            self.set_status(f"{tr('status.ready')}{lang_suffix}")
        self._apply_voice_state()

        _short, _lang, text, error, _elapsed = results[0]
        if _short:
            self._last_engine = _short
            if not self._engine_key:
                self._update_mode_label()
        if error:
            self._append_error(error)
            return
        self._append_text(text)
        if self.insert_check.isChecked():
            insert_text(text)

    def _append_text(self, text: str) -> None:
        if not text:
            return
        if self.text.toPlainText().strip():
            self.text.append("")
        self.text.insertPlainText(text)
        self._scroll_bottom()

    def _append_error(self, error: str) -> None:
        self.text.append(f"<div style='color:#ff8fa3;font-size:9pt'>{_escape(error)}</div>")
        self._scroll_bottom()
        self.set_status(tr("status.error"), "#ff8fa3")

    def _scroll_bottom(self) -> None:
        QTimer.singleShot(0, self._do_scroll_bottom)

    def _do_scroll_bottom(self) -> None:
        bar = self.text.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _on_models_ready(self) -> None:
        self._models_ready = True
        if not self.recorder.running and not self._processing:
            self.set_status(tr("status.ready"))

    def _on_error(self, message: str) -> None:
        self.set_status(message, "#ff8fa3")
        self._append_error(message)

    # --- настройки и первый запуск -----------------------------------------------

    def _check_first_run(self) -> None:
        if models.available_engines():
            return
        self.set_status(tr("status.choose_engine"), "#ffd27a")
        self._open_settings()

    def _open_settings(self) -> None:
        dialog = ModelsDialog(self)
        dialog.exec()
        self._apply_hotkey(HotkeySpec.from_json(self.settings.value("hotkey")))
        self._reload_engines()

    def _apply_hotkey(self, spec: HotkeySpec) -> None:
        self.hotkey.set_spec(spec)
        self.settings.setValue("hotkey", spec.to_json())
        self.text.setPlaceholderText(tr("placeholder", hotkey=spec.label()))
        self.hotkey_hint.setText(spec.label())

    def _reload_engines(self) -> None:
        available = models.available_engines()
        self._models_ready = False
        self.engines.clear_errors()
        # Движок могли выключить в настройках — тогда возвращаемся к «Авто».
        if self._engine_key and self._engine_key not in available:
            self._engine_key = ""
            self.settings.setValue("engine", "")
            self._update_mode_label()
        if not available:
            self.set_status(tr("status.no_engines"), "#ffd27a")
            return
        self.recognizer.preload(self._preload_for_mode())

    # --- сервис ----------------------------------------------------------------

    def set_status(self, text: str, color: str = "#8b93a7") -> None:
        self.status.setText(text)
        self.status.setStyleSheet(f"color: {color};")
        short = text.rstrip("…")
        self.status_compact.setText(short)
        self.status_compact.setStyleSheet(f"color: {color};")

    def _copy_all(self) -> None:
        text = self.text.toPlainText().strip()
        if text:
            QGuiApplication.clipboard().setText(text)
            self.set_status(tr("status.copied"))

    def _clear(self) -> None:
        self.text.clear()
        if not self.recorder.running:
            self.set_status(tr("status.ready"))

    @staticmethod
    def _repolish(widget) -> None:
        widget.style().unpolish(widget)
        widget.style().polish(widget)

    def closeEvent(self, event) -> None:  # noqa: N802
        # Крестик (и Alt+F4) закрывает программу; свернуть в трей — кнопка «—».
        event.accept()
        self._quit()

    # --- перетаскивание и изменение размера окна ----------------------------------

    RESIZE_EDGE = 7

    def _is_interactive(self, pos: QPoint) -> bool:
        node = self.childAt(pos)
        while node is not None and node is not self.card:
            if isinstance(node, (QPushButton, QCheckBox, QTextEdit)):
                return True
            node = node.parentWidget()
        return False

    def _edges_at(self, pos: QPoint) -> set[str]:
        if self._compact:
            return set()
        g = self.card.geometry()
        edges: set[str] = set()
        if abs(pos.x() - g.left()) <= self.RESIZE_EDGE:
            edges.add("left")
        if abs(pos.x() - g.right()) <= self.RESIZE_EDGE:
            edges.add("right")
        if abs(pos.y() - g.top()) <= self.RESIZE_EDGE:
            edges.add("top")
        if abs(pos.y() - g.bottom()) <= self.RESIZE_EDGE:
            edges.add("bottom")
        return edges

    @staticmethod
    def _resize_cursor(edges: set[str]):
        if edges in ({"left", "top"}, {"right", "bottom"}):
            return Qt.SizeFDiagCursor
        if edges in ({"right", "top"}, {"left", "bottom"}):
            return Qt.SizeBDiagCursor
        if edges & {"left", "right"}:
            return Qt.SizeHorCursor
        return Qt.SizeVerCursor

    def _resize_to(self, global_pos: QPoint) -> None:
        delta = global_pos - self._resize_start
        rect = QRect(self._resize_geometry)
        if "left" in self._resize_edges_set:
            rect.setLeft(rect.left() + delta.x())
        if "right" in self._resize_edges_set:
            rect.setRight(rect.right() + delta.x())
        if "top" in self._resize_edges_set:
            rect.setTop(rect.top() + delta.y())
        if "bottom" in self._resize_edges_set:
            rect.setBottom(rect.bottom() + delta.y())
        min_w, min_h = MIN_FULL_SIZE
        if rect.width() < min_w:
            if "left" in self._resize_edges_set:
                rect.setLeft(rect.right() - min_w + 1)
            else:
                rect.setRight(rect.left() + min_w - 1)
        if rect.height() < min_h:
            if "top" in self._resize_edges_set:
                rect.setTop(rect.bottom() - min_h + 1)
            else:
                rect.setBottom(rect.top() + min_h - 1)
        self.setGeometry(rect)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        pos = event.position().toPoint()
        edges = self._edges_at(pos)
        if event.button() == Qt.LeftButton and edges:
            self._resize_edges_set = edges
            self._resize_start = event.globalPosition().toPoint()
            self._resize_geometry = self.geometry()
            return
        if event.button() == Qt.LeftButton and not self._is_interactive(pos):
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        pos = event.position().toPoint()
        if self._resize_edges_set:
            self._resize_to(event.globalPosition().toPoint())
        elif self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
        else:
            edges = self._edges_at(pos)
            if edges:
                self.setCursor(self._resize_cursor(edges))
            elif not self._is_interactive(pos):
                self.setCursor(Qt.SizeAllCursor)
            else:
                self.unsetCursor()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self._resize_edges_set:
            self._resize_edges_set = set()
            if not self._compact:
                self._full_size = self.size()
                self.settings.setValue("size", self._full_size)
            self.unsetCursor()
        self._drag_pos = None
        super().mouseReleaseEvent(event)


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
