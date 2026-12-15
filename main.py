"""CLIPCAT Desktop · punto de entrada."""
import sys

from PySide6.QtCore import QDir, QLockFile
from PySide6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from config.settings import BRAND, HOTKEY_DEFAULT
from core.hotkey import HotkeyListener
from ui.fonts import load_fonts
from ui.floating_cat import FloatingCat
from ui.icons import logo_icon
from ui.main_window import MainWindow
from ui.styles import build_style
from ui.tray import TrayController


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(BRAND)
    app.setQuitOnLastWindowClosed(False)  # vive en la bandeja aunque cierres la ventana
    app.setWindowIcon(logo_icon(64))
    load_fonts()
    app.setStyleSheet(build_style())

    # Solo una copia a la vez: dos copias se pelearían por el atajo de teclado.
    lock = QLockFile(QDir.tempPath() + "/clipnova_desktop.lock")
    if not lock.tryLock(100):
        QMessageBox.information(None, BRAND, f"{BRAND} ya se está ejecutando.\n"
                                "Búscalo en el icono junto al reloj de Windows.")
        return 0

    hotkey = HotkeyListener(HOTKEY_DEFAULT)
    window = MainWindow(hotkey)
    hotkey.triggered.connect(window.show_with_clipboard)
    hotkey.start()
    window.refresh_footer()

    tray = None
    if QSystemTrayIcon.isSystemTrayAvailable():
        tray = TrayController(window, app)
    else:
        window.has_tray = False  # sin bandeja, cerrar la ventana cierra la app

    window.cat = FloatingCat(window)
    window.cat.apply_setting()

    app.aboutToQuit.connect(hotkey.stop)
    app.aboutToQuit.connect(window.shutdown)
    window.show()
    code = app.exec()
    lock.unlock()
    return code


if __name__ == "__main__":
    sys.exit(main())
