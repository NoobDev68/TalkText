"""Проверка вставки: текст печатается в активное поле, буфер обмена не трогается."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication, QLineEdit  # noqa: E402

from app.win import insert_text  # noqa: E402

CHECK = "Проверка вставки номер один"

app = QApplication(sys.argv)
edit = QLineEdit()
edit.show()
edit.setFocus()
edit.activateWindow()


def do_insert() -> None:
    insert_text(CHECK)


def check() -> None:
    print("в поле:", repr(edit.text()))
    print("успех" if edit.text() == CHECK else "ПРОВАЛ")
    app.quit()


QTimer.singleShot(600, do_insert)
QTimer.singleShot(1600, check)
app.exec()
