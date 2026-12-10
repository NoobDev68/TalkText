"""Интеграция с Windows: вставка текста и поведение окна."""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import time

user32 = ctypes.windll.user32

VK_RETURN = 0x0D
VK_TAB = 0x09
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
INPUT_KEYBOARD = 1
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080

# Сколько событий клавиатуры отправлять за один раз и пауза между порциями:
# медленные поля (браузер, Electron) теряют символы, если слать всё разом.
_BATCH = 32
_PAUSE = 0.004


class _MOUSEINPUT(ctypes.Structure):
    _fields_ = (
        ("dx", wt.LONG),
        ("dy", wt.LONG),
        ("mouseData", wt.DWORD),
        ("dwFlags", wt.DWORD),
        ("time", wt.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    )


class _KEYBDINPUT(ctypes.Structure):
    _fields_ = (
        ("wVk", wt.WORD),
        ("wScan", wt.WORD),
        ("dwFlags", wt.DWORD),
        ("time", wt.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    )


class _HARDWAREINPUT(ctypes.Structure):
    _fields_ = (("uMsg", wt.DWORD), ("wParamL", wt.WORD), ("wParamH", wt.WORD))


class _INPUTUNION(ctypes.Union):
    _fields_ = (("mi", _MOUSEINPUT), ("ki", _KEYBDINPUT), ("hi", _HARDWAREINPUT))


class _INPUT(ctypes.Structure):
    _fields_ = (("type", wt.DWORD), ("u", _INPUTUNION))


def make_noactivate(hwnd: int) -> None:
    """Не даёт окну забирать фокус: вставка всегда идёт в активное поле пользователя."""
    style = user32.GetWindowLongW(hwnd, -20)  # GWL_EXSTYLE
    user32.SetWindowLongW(hwnd, -20, style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW)


def _event(char: str, key_up: bool) -> _INPUT:
    event = _INPUT(type=INPUT_KEYBOARD)
    if char == "\n":
        vk, scan, flags = VK_RETURN, 0, 0
    elif char == "\t":
        vk, scan, flags = VK_TAB, 0, 0
    else:
        vk, scan, flags = 0, ord(char), KEYEVENTF_UNICODE
    if key_up:
        flags |= KEYEVENTF_KEYUP
    event.u.ki = _KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
    return event


def insert_text(text: str) -> None:
    """Печатает текст в активное окно символами Unicode.

    Буфер обмена не трогаем: в отличие от Ctrl+V, диктовка не затирает то, что
    пользователь скопировал раньше.
    """
    if not text:
        return
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    events: list[_INPUT] = []
    for char in text:
        if ord(char) > 0xFFFF:  # эмодзи и прочее вне BMP не шлём
            continue
        events.append(_event(char, False))
        events.append(_event(char, True))
    if not events:
        return
    for start in range(0, len(events), _BATCH):
        part = events[start : start + _BATCH]
        array = (_INPUT * len(part))(*part)
        user32.SendInput(len(part), ctypes.byref(array), ctypes.sizeof(_INPUT))
        if start + _BATCH < len(events):
            time.sleep(_PAUSE)
