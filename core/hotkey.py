"""Atajo de teclado global.

La librería 'keyboard' avisa desde un hilo propio. Tocar ventanas desde ahí hace que
Qt falle, así que solo emitimos una señal y Qt la entrega en el hilo de la pantalla.
"""
from PySide6.QtCore import QObject, Signal

from config.settings import HOTKEY_DEFAULT


class HotkeyListener(QObject):
    triggered = Signal()

    def __init__(self, hotkey: str = HOTKEY_DEFAULT, parent=None):
        super().__init__(parent)
        self.hotkey = hotkey
        self.active = False
        self.error = ""
        self._handle = None

    def start(self) -> bool:
        try:
            import keyboard
            self._handle = keyboard.add_hotkey(self.hotkey, self.triggered.emit, suppress=False)
            self.active = True
            self.error = ""
        except Exception as exc:  # falta de permisos, sistema no compatible...
            self.active = False
            self.error = str(exc)
        return self.active

    def stop(self) -> None:
        if self.active and self._handle is not None:
            try:
                import keyboard
                keyboard.remove_hotkey(self._handle)
            except Exception:
                pass
        self.active = False
        self._handle = None
