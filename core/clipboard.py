from PySide6.QtWidgets import QApplication


def get_clipboard_text() -> str:
    return QApplication.clipboard().text().strip()


def set_clipboard_text(text: str) -> None:
    QApplication.clipboard().setText(text)
