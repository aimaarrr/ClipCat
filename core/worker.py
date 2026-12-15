"""Hilos de trabajo: la IA nunca se ejecuta en el hilo de la pantalla."""
from PySide6.QtCore import QThread, Signal

from ai.factory import run_action


class CallWorker(QThread):
    """Ejecuta cualquier función en segundo plano y devuelve su resultado."""

    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, func, *args, parent=None):
        super().__init__(parent)
        self._func, self._args = func, args

    def run(self):
        try:
            self.succeeded.emit(self._func(*self._args))
        except Exception as exc:
            self.failed.emit(str(exc) or exc.__class__.__name__)


class AIWorker(CallWorker):
    def __init__(self, action: str, text: str, parent=None):
        super().__init__(run_action, action, text, parent=parent)
        self.action, self.text = action, text
