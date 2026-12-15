from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from ui.icons import logo_icon


class TrayController:
    """Icono junto al reloj de Windows con su menú."""

    def __init__(self, window, app):
        self.window = window
        self.app = app
        self.tray = QSystemTrayIcon(logo_icon(64), app)
        self.tray.setToolTip("CLIPCAT · Intelligent Clipboard")

        self.menu = QMenu()
        self._add("Abrir CLIPCAT", window.show_window)
        self._add("Abrir con el texto copiado", window.show_with_clipboard)
        self.menu.addSeparator()
        self._add("Ajustes", window.open_settings)
        self.menu.addSeparator()
        self._add("Salir de CLIPCAT", self.quit)

        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._activated)
        self.tray.show()

    def _add(self, text, slot):
        action = QAction(text, self.menu)
        action.triggered.connect(lambda _=False: slot())
        self.menu.addAction(action)

    def _activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger,
                      QSystemTrayIcon.ActivationReason.DoubleClick):
            self.window.show_window()

    def quit(self):
        self.tray.hide()
        self.app.quit()
