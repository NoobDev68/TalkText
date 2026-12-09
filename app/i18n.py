"""Локализация интерфейса: русский и английский, переключение без перезапуска."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal

# key: (русский, английский)
_STRINGS: dict[str, tuple[str, str]] = {
    # окно
    "placeholder": (
        "Нажмите ▶ или {hotkey} и говорите…",
        "Press ▶ or {hotkey} and speak…",
    ),
    "credits": ("Создатели: ThreeR и DeepSeek", "Creators: ThreeR and DeepSeek"),
    "status.ready": ("Готов", "Ready"),
    "status.listening": ("Слушаю…", "Listening…"),
    "status.speaking": ("Говорите…", "Speak…"),
    "status.recognizing": ("Распознаю…", "Recognizing…"),
    "status.loading": ("Загружаю модель…", "Loading model…"),
    "status.error": ("Ошибка распознавания", "Recognition error"),
    "status.copied": ("Скопировано", "Copied"),
    "status.last": (
        "Последняя фраза: {engine} · язык {lang} · {sec:.2f} с",
        "Last phrase: {engine} · language {lang} · {sec:.2f} s",
    ),
    "status.no_engines": ("Нет движков — нажмите ⚙", "No engines — open settings ⚙"),
    "status.choose_engine": ("Выберите движок в настройках ⚙", "Choose an engine in settings ⚙"),
    "status.need_english": (
        "Для английского скачайте Whisper turbo (видеокарта) или small/base (процессор)",
        "For English download Whisper turbo (GPU) or small/base (CPU)",
    ),
    "status.hotkey_busy": (
        "Горячая клавиша занята другой программой",
        "The hotkey is taken by another app",
    ),
    "btn.copy": ("Копировать", "Copy"),
    "btn.clear": ("Очистить", "Clear"),
    "btn.insert": ("Вставлять", "Insert"),
    "btn.insert.tip": (
        "Автоматически вставлять распознанный текст в активное окно",
        "Automatically insert recognized text into the active window",
    ),
    "btn.lang.tip": ("Язык распознавания", "Recognition language"),
    "btn.engine.tip": ("Движок распознавания", "Recognition engine"),
    "btn.picker.tip": (
        "Выбрать язык и движок распознавания",
        "Choose recognition language and engine",
    ),
    "mode.auto": ("Авто RU/EN", "Auto RU/EN"),
    "mode.ru": ("Русский", "Russian"),
    "mode.en": ("English", "English"),
    "menu.language": ("Язык", "Language"),
    "menu.engine": ("Движок", "Engine"),
    "engine.auto": ("Авто — по языку", "Auto — by language"),
    "engine.auto.short": ("Авто", "Auto"),
    "mode.auto.tip": (
        "Язык каждой фразы определяется автоматически: русская идёт в GigaAM, английская в Whisper",
        "Each phrase's language is detected: Russian goes to GigaAM, English to Whisper",
    ),
    "mode.ru.tip": ("Всё считать русским, определение языка не запускать", "Treat everything as Russian"),
    "mode.en.tip": ("Всё считать английским, определение языка не запускать", "Treat everything as English"),
    "engine.auto.tip": (
        "Подбирать движок под язык каждой фразы (рекомендуется)",
        "Pick the engine for each phrase's language (recommended)",
    ),
    "engine.gigaam.tip": (
        "Русский на процессоре: самый быстрый (~0.5 с), устойчив к шуму; точнее — Parakeet Ultra",
        "Russian on the CPU: the fastest (~0.5 s), noise-resistant; Parakeet Ultra is more accurate",
    ),
    "engine.parakeet_ultra.tip": (
        "Русский и английский на процессоре: как v3 по точности, но вдвое медленнее; "
        "сильнее на остальных 23 языках",
        "Russian and English on the CPU: as accurate as v3 but twice as slow; "
        "stronger on the other 23 languages",
    ),
    "engine.parakeet_v3.tip": (
        "Русский и английский на процессоре: точнее GigaAM, ~0.6 с на фразу",
        "Russian and English on the CPU: more accurate than GigaAM, ~0.6 s per phrase",
    ),
    "engine.canary_1b_v2.tip": (
        "Canary 1B v2: 25 языков и перевод, но тяжелее (1 ГБ) и медленнее (~2 с)",
        "Canary 1B v2: 25 languages and translation, but heavier (1 GB) and slower (~2 s)",
    ),
    "engine.whisper_ru.tip": (
        "Русский: лучший WER в тишине, но на шуме слабее GigaAM; нужна видеокарта",
        "Russian: best WER in a quiet room, weaker in noise than GigaAM; needs a GPU",
    ),
    "engine.whisper_turbo.tip": (
        "Английский: лучший WER и 0.3 с на фразу; нужна видеокарта",
        "English: best WER and 0.3 s per phrase; needs a GPU",
    ),
    "engine.whisper_small.tip": (
        "Английский без видеокарты; на процессоре ~6 с на фразу",
        "English without a GPU; ~6 s per phrase on the CPU",
    ),
    "engine.whisper_base.tip": (
        "Английский для слабых ПК: 102 МБ, 0.9 с на фразу",
        "English for weak PCs: 102 MB, 0.9 s per phrase",
    ),
    "engine.gigaam_ml.tip": (
        "Казахский, киргизский, узбекский; без пунктуации",
        "Kazakh, Kyrgyz, Uzbek; no punctuation",
    ),
    "engine.gigaam": ("GigaAM v3", "GigaAM v3"),
    "engine.gigaam.short": ("GigaAM", "GigaAM"),
    "engine.parakeet_ultra": ("Parakeet Ultra", "Parakeet Ultra"),
    "engine.parakeet_ultra.short": ("Parakeet", "Parakeet"),
    "engine.parakeet_v3": ("Parakeet TDT v3", "Parakeet TDT v3"),
    "engine.parakeet_v3.short": ("Parakeet v3", "Parakeet v3"),
    "engine.canary_1b_v2": ("Canary 1B v2", "Canary 1B v2"),
    "engine.canary_1b_v2.short": ("Canary", "Canary"),
    "engine.whisper_ru.short": ("Podlodka", "Podlodka"),
    "engine.whisper_turbo.short": ("turbo", "turbo"),
    "engine.whisper_small.short": ("small", "small"),
    "engine.whisper_base.short": ("base", "base"),
    "engine.gigaam_ml.short": ("Multilingual", "Multilingual"),
    "engine.whisper": ("Whisper large-v3", "Whisper large-v3"),
    "engine.whisper_ru": ("Whisper turbo RU (Podlodka)", "Whisper turbo RU (Podlodka)"),
    "engine.whisper_turbo": ("Whisper large-v3-turbo", "Whisper large-v3-turbo"),
    "engine.whisper_small": ("Whisper small", "Whisper small"),
    "engine.whisper_base": ("Whisper base", "Whisper base"),
    "engine.gigaam_ml": ("GigaAM Multilingual", "GigaAM Multilingual"),
    "btn.settings.tip": ("Настройки: движки и горячая клавиша", "Settings: engines and hotkey"),
    "btn.compact.tip": ("Компактный режим", "Compact mode"),
    "btn.expand.tip": ("Полное окно с текстом", "Full window with text"),
    "btn.minimize.tip": ("Свернуть в трей", "Minimize to tray"),
    "btn.close.tip": ("Закрыть приложение", "Close the app"),
    "btn.language.tip": ("Переключить язык интерфейса на English", "Switch interface language to Русский"),
    "hotkey.tip": (
        "Текущая горячая клавиша (меняется в настройках)",
        "Current hotkey (change it in settings)",
    ),
    # трей
    "tray.tooltip.ready": ("TalkText — готов", "TalkText — ready"),
    "tray.tooltip.recording": ("TalkText — слушаю", "TalkText — listening"),
    "tray.hide": ("Скрыть окно", "Hide window"),
    "tray.show": ("Показать окно", "Show window"),
    "tray.start": ("Начать распознавание", "Start recognition"),
    "tray.stop": ("Остановить распознавание", "Stop recognition"),
    "tray.quit": ("Закрыть TalkText", "Quit TalkText"),
    "tray.notify": (
        "Свёрнуто в трей. Клик по значку — вернуть окно.",
        "Minimized to tray. Click the icon to restore the window.",
    ),
    # настройки
    "dlg.title": ("Настройки", "Settings"),
    "dlg.hotkey": ("Горячая клавиша", "Hotkey"),
    "dlg.autostart": ("Автозапуск", "Autostart"),
    "dlg.autostart.check": ("Запускать при входе в Windows", "Run at Windows startup"),
    "btn.autoclear": ("Автоочистка", "Auto-clear"),
    "btn.autoclear.tip": (
        "Очищать историю перед каждой новой записью: остаётся только текст текущей диктовки",
        "Clear the history before each new recording: only the current dictation stays",
    ),
    "dlg.donate": ("Отблагодарить автора", "Support the author"),
    "dlg.donate.tip": ("Открыть страницу донатов в браузере", "Open the donation page in a browser"),
    "dlg.cancel": ("Отмена", "Cancel"),
    "dlg.apply": ("Применить", "Apply"),
    "dlg.delete": ("Удалить", "Delete"),
    "dlg.delete.tip": ("Удалить движок с диска", "Delete the engine from disk"),
    "dlg.recommended": ("Рекомендовано", "Recommended"),
    "dlg.recommend.tip": (
        "Подобрать движки под этот компьютер: видеокарта, память, свободное место. "
        "С ненужных движков галочки снимаются — файлы уже установленных остаются на диске",
        "Pick engines that fit this PC: GPU, memory, free disk space. Unneeded engines "
        "get unchecked — files of already installed ones stay on disk",
    ),
    "dlg.recommend.nothing": (
        "мало свободного места на диске — галочки оставлены как были",
        "not enough free disk space — the checkboxes were left as they were",
    ),
    "dlg.recommend.slow": (
        "видеокарты нет: английский будет считаться на процессоре — около 6 секунд на фразу",
        "no GPU: English will run on the CPU — about 6 seconds per phrase",
    ),
    "dlg.installed": ("Установлена · {mb} МБ на диске", "Installed · {mb} MB on disk"),
    "dlg.disabled": ("выключена", "disabled"),
    "dlg.use.tip": (
        "Использовать этот движок. Снятая галочка файлы не удаляет — движок просто "
        "пропадает из выбора в окне; удаление — кнопкой «Удалить»",
        "Use this engine. Unchecking keeps the files — the engine just disappears from "
        "the window's picker; use the Delete button to remove it",
    ),
    "dlg.missing": ("Не установлена · потребуется ~{mb} МБ", "Not installed · ~{mb} MB to download"),
    "dlg.cancel_download": ("Отменить скачивание", "Cancel download"),
    "dlg.cancelling": ("Отменяю…", "Cancelling…"),
    "dlg.downloading": (
        "{title}: {done} из {total} МБ ({pct}%)",
        "{title}: {done} of {total} MB ({pct}%)",
    ),
    "dlg.cancelled": (
        "Скачивание отменено. Уже загруженное сохранено — можно продолжить позже.",
        "Download cancelled. Already downloaded is kept — you can continue later.",
    ),
    "dlg.delete.title": ("Удалить движок?", "Delete engine?"),
    "dlg.delete.question": (
        "Удалить «{title}» с диска?\nЕго можно будет скачать снова.",
        "Delete «{title}» from disk?\nYou can download it again.",
    ),
    "dlg.error.title": ("Ошибка загрузки", "Download error"),
    "dlg.capture": ("Нажмите комбинацию…", "Press a combination…"),
    "dlg.hint": (
        "Кликните кнопку «Рекомендовано», чтобы автоматически выбрать движок распознавания "
        "под характеристики Вашего ПК. Либо выберите движки вручную. Кнопка «Применить» "
        "запустит скачивание.",
        "Click “Recommended” to pick the recognition engine for your PC automatically. "
        "Or choose engines manually. The “Apply” button starts the download.",
    ),
    "dlg.autostart.error": (
        "Не удалось изменить автозапуск: {error}",
        "Could not change autostart: {error}",
    ),
    # движки
    "model.gigaam.title": ("GigaAM v3 — русский, самый быстрый", "GigaAM v3 — Russian, the fastest"),
    "model.gigaam.badge": ("Русский", "Russian"),
    "model.gigaam.b1": (
        "Русский: WER 2.3% в тишине и 3.9% при шуме 20 дБ на нашем тесте Golos",
        "Russian: 2.3% WER in silence and 3.9% in 20 dB noise on our Golos test",
    ),
    "model.gigaam.b2": (
        "Всегда ставит пунктуацию и заглавные буквы; ~0.5 с на фразу",
        "Always adds punctuation and capitalization; ~0.5 s per phrase",
    ),
    "model.gigaam.b3": (
        "216 МБ, работает на процессоре; точнее — Parakeet",
        "216 MB, runs on the CPU; Parakeet is more accurate",
    ),
    "model.parakeet_ultra.title": (
        "Parakeet Ultra — 25 языков, версия moondream",
        "Parakeet Ultra — 25 languages, the moondream fine-tune",
    ),
    "model.parakeet_ultra.badge": ("Русский · Английский", "Russian · English"),
    "model.parakeet_ultra.b1": (
        "Русский: WER 0.8% в тишине и 3.4% при шуме 20 дБ — как у Parakeet v3, но вдвое медленнее",
        "Russian: 0.8% WER in silence and 3.4% in 20 dB noise — like Parakeet v3 but twice as slow",
    ),
    "model.parakeet_ultra.b2": (
        "Английский — на уровне Whisper turbo; ставит пунктуацию и заглавные буквы",
        "English — on par with Whisper turbo; adds punctuation and capitalization",
    ),
    "model.parakeet_ultra.b3": (
        "636 МБ, работает на процессоре; ~1.1 с на фразу",
        "636 MB, runs on the CPU; ~1.1 s per phrase",
    ),
    "model.parakeet_v3.title": (
        "Parakeet TDT 0.6B v3 — русский и английский, по умолчанию",
        "Parakeet TDT 0.6B v3 — Russian and English, default",
    ),
    "model.parakeet_v3.badge": ("Русский · Английский", "Russian · English"),
    "model.parakeet_v3.b1": (
        "Русский: WER 0.8% в тишине и 2.9% при шуме 20 дБ — точнее GigaAM (2.3% и 3.9%)",
        "Russian: 0.8% WER in silence and 2.9% in 20 dB noise — better than GigaAM (2.3% / 3.9%)",
    ),
    "model.parakeet_v3.b2": (
        "Английский — на уровне Whisper turbo; пунктуация, заглавные буквы, 25 языков",
        "English — on par with Whisper turbo; punctuation, capitalization, 25 languages",
    ),
    "model.parakeet_v3.b3": (
        "640 МБ, работает на процессоре; ~0.6 с на фразу — вдвое быстрее Ultra",
        "640 MB, runs on the CPU; ~0.6 s per phrase — twice as fast as Ultra",
    ),
    "model.canary_1b_v2.title": (
        "Canary 1B v2 — 25 языков",
        "Canary 1B v2 — 25 languages",
    ),
    "model.canary_1b_v2.badge": ("25 языков", "25 languages"),
    "model.canary_1b_v2.b1": (
        "NVIDIA Canary: 25 европейских языков, умеет переводить речь на английский",
        "NVIDIA Canary: 25 European languages, can translate speech into English",
    ),
    "model.canary_1b_v2.b2": (
        "Тяжелее Parakeet: 1 ГБ на диске и ~1.3 с на фразу на процессоре",
        "Heavier than Parakeet: 1 GB on disk and ~1.3 s per phrase on the CPU",
    ),
    "model.canary_1b_v2.b3": (
        "Для русского и английского есть движки точнее и быстрее",
        "For Russian and English there are engines that are more accurate and faster",
    ),
    "model.whisper_ru.title": (
        "Whisper-Podlodka-Turbo — русский для тихой комнаты",
        "Whisper-Podlodka-Turbo — Russian for a quiet room",
    ),
    "model.whisper_ru.badge": ("Русский", "Russian"),
    "model.whisper_ru.b1": (
        "Русский: дообучен на русском датасете Podlodka, с пунктуацией",
        "Russian: fine-tuned on the Russian Podlodka dataset, with punctuation",
    ),
    "model.whisper_ru.b2": (
        "На шуме уступает Parakeet и GigaAM — берите для тихой комнаты",
        "Weaker in noise than Parakeet and GigaAM — use it in a quiet room",
    ),
    "model.whisper_ru.b3": (
        "1.5 ГБ и видеокарта NVIDIA; английский — как turbo, с пунктуацией",
        "1.5 GB and an NVIDIA GPU; English is like turbo, with punctuation",
    ),
    "model.whisper_turbo.title": (
        "Whisper large-v3-turbo — английский, быстрый",
        "Whisper large-v3-turbo — English, fast",
    ),
    "model.whisper_turbo.badge": ("Английский", "English"),
    "model.whisper_turbo.b1": (
        "Английский: WER 2.9% на чистой речи, 4.9% на сложной — лучший",
        "English: 2.9% WER on clean speech, 4.9% on hard speech — the best",
    ),
    "model.whisper_turbo.b2": (
        "0.3 с на фразу на видеокарте; пунктуация и заглавные",
        "0.3 s per phrase on GPU; punctuation and capitalization",
    ),
    "model.whisper_turbo.b3": (
        "1.5 ГБ, видеокарта NVIDIA обязательна — без неё не заработает",
        "1.5 GB, an NVIDIA GPU is required — it won't run without one",
    ),
    "model.whisper_small.title": (
        "Whisper small — английский без видеокарты",
        "Whisper small — English without a GPU",
    ),
    "model.whisper_small.badge": ("Английский", "English"),
    "model.whisper_small.b1": (
        "Английский: WER 3.0% — точнее base, но грубее turbo",
        "English: 3.0% WER — better than base, rougher than turbo",
    ),
    "model.whisper_small.b2": (
        "На процессоре медленно: ~6 секунд на фразу (на видеокарте 0.2 с)",
        "Slow on the CPU: ~6 seconds per phrase (0.2 s on a GPU)",
    ),
    "model.whisper_small.b3": (
        "463 МБ; работает и на процессоре, и на видеокарте",
        "463 MB; works on the CPU and on a GPU",
    ),
    "model.whisper_base.title": ("Whisper base — английский, самый лёгкий", "Whisper base — English, the lightest"),
    "model.whisper_base.badge": ("Английский", "English"),
    "model.whisper_base.b1": (
        "Английский: WER 3.7% — грубее small, зато 0.9 с на фразу",
        "English: 3.7% WER — rougher than small but 0.9 s per phrase",
    ),
    "model.whisper_base.b2": (
        "102 МБ — вариант для очень слабых и старых ПК",
        "102 MB — the option for very weak and old PCs",
    ),
    "model.whisper_base.b3": (
        "Только процессор; пунктуацию и заглавные ставит",
        "CPU only; adds punctuation and capitalization",
    ),
    "model.gigaam_ml.title": (
        "GigaAM Multilingual — казахский, киргизский, узбекский",
        "GigaAM Multilingual — Kazakh, Kyrgyz, Uzbek",
    ),
    "model.gigaam_ml.badge": ("RU + EN", "RU + EN"),
    "model.gigaam_ml.b1": (
        "Единственный движок для казахского, киргизского и узбекского",
        "The only engine for Kazakh, Kyrgyz and Uzbek",
    ),
    "model.gigaam_ml.b2": (
        "Русский: WER 5.5% — лучший, но без пунктуации и заглавных",
        "Russian: 5.5% WER — the best, but no punctuation or capitalization",
    ),
    "model.gigaam_ml.b3": (
        "214 МБ, процессор; английский пишет кириллицей — не его случай",
        "214 MB, CPU; writes English in Cyrillic — not the one for English",
    ),
    "model.cuda.title": (
        "Библиотеки NVIDIA (для Whisper)",
        "NVIDIA libraries (for Whisper)",
    ),
}

LANGUAGES = ("ru", "en")


class _I18n(QObject):
    changed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._lang = "ru"

    @property
    def language(self) -> str:
        return self._lang

    def set_language(self, lang: str) -> None:
        if lang not in LANGUAGES or lang == self._lang:
            return
        self._lang = lang
        self.changed.emit(lang)

    def tr(self, key: str, **kwargs: object) -> str:
        pair = _STRINGS.get(key)
        if pair is None:
            return key
        text = pair[0] if self._lang == "ru" else pair[1]
        return text.format(**kwargs) if kwargs else text


i18n = _I18n()


def tr(key: str, **kwargs: object) -> str:
    return i18n.tr(key, **kwargs)


def set_language(lang: str) -> None:
    i18n.set_language(lang)


def current_language() -> str:
    return i18n.language
