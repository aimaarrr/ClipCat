"""Ventana para ver una operación anterior completa."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QTextEdit, QVBoxLayout,
)

from core.clipboard import set_clipboard_text
from ui.icons import icon
from ui.winutils import dark_title_bar, fit_height


class HistoryDialog(QDialog):
    """Muestra el texto original y el resultado de una operación guardada."""

    reuse_requested = Signal(str)  # pide cargar el texto original en la ventana principal

    def __init__(self, history, op_id: int, parent=None):
        super().__init__(parent)
        self.history = history
        self.op_id = op_id
        self.deleted = False
        row = history.get(op_id)
        self.setWindowTitle("CLIPCAT · Operación guardada")
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        self.setFixedSize(400, fit_height(520))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        if row is None:
            self.original = self.result = ""
            layout.addWidget(QLabel("Esta operación ya no existe."))
            close = QPushButton("Cerrar")
            close.clicked.connect(self.reject)
            layout.addWidget(close)
            return

        _, action, self.original, self.result, created = row
        title = QLabel(f"{action.upper()}  ·  {created}")
        title.setObjectName("section")
        layout.addWidget(title)

        layout.addWidget(self._caption("TEXTO ORIGINAL"))
        original_box = QTextEdit(self.original)
        original_box.setReadOnly(True)
        layout.addWidget(original_box, 1)

        layout.addWidget(self._caption("RESULTADO"))
        result_box = QTextEdit(self.result)
        result_box.setReadOnly(True)
        layout.addWidget(result_box, 1)

        buttons = QHBoxLayout()
        copy = QPushButton(" Copiar resultado")
        copy.setIcon(icon("copy", "#FFFFFF", 16))
        copy.clicked.connect(self._copy)
        reuse = QPushButton("Usar el texto original")
        reuse.setObjectName("secondary")
        reuse.clicked.connect(self._reuse)
        delete = QPushButton()
        delete.setObjectName("iconbtn")
        delete.setIcon(icon("trash", "#FF8A80", 18))
        delete.setFixedSize(34, 32)
        delete.setToolTip("Eliminar esta operación")
        delete.clicked.connect(self._delete)
        buttons.addWidget(copy, 1)
        buttons.addWidget(reuse, 1)
        buttons.addWidget(delete)
        layout.addLayout(buttons)

    @staticmethod
    def _caption(text):
        label = QLabel(text)
        label.setObjectName("muted")
        return label

    def showEvent(self, event):
        super().showEvent(event)
        dark_title_bar(self)

    def _copy(self):
        set_clipboard_text(self.result)

    def _reuse(self):
        self.reuse_requested.emit(self.original)
        self.accept()

    def _delete(self):
        answer = QMessageBox.question(self, "Eliminar", "¿Eliminar esta operación del historial?")
        if answer == QMessageBox.Yes:
            self.history.delete(self.op_id)
            self.deleted = True
            self.accept()
