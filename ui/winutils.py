"""Pequeños detalles propios de Windows. En otros sistemas no hacen nada."""
import sys


def dark_title_bar(widget) -> None:
    """Pone la barra de título de la ventana en modo oscuro (Windows 10 20H1 o superior)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        hwnd = int(widget.winId())
        value = ctypes.c_int(1)
        for attribute in (20, 19):  # 20 = Windows 11 / 10 reciente, 19 = Windows 10 antiguo
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attribute, ctypes.byref(value), ctypes.sizeof(value)
            )
    except Exception:
        pass


def fit_height(preferred: int, margin: int = 80, minimum: int = 420) -> int:
    """Altura de ventana que cabe en la pantalla: la preferida, o menos si la pantalla es pequeña.

    «margin» reserva sitio para la barra de título y la barra de tareas de Windows.
    """
    from PySide6.QtGui import QGuiApplication
    screen = QGuiApplication.primaryScreen()
    if screen is None:
        return preferred
    available = screen.availableGeometry().height() - margin
    return max(minimum, min(preferred, available))


def bring_to_front(window) -> None:
    """Trae la ventana al frente. Windows a veces la deja detrás si la orden viene de otro
    programa, así que se «engaña» un instante con la tecla Alt para que respete la orden."""
    import sys
    window.showNormal()
    window.raise_()
    window.activateWindow()
    if sys.platform != "win32":
        return
    try:
        import ctypes
        user32 = ctypes.windll.user32
        hwnd = int(window.winId())
        user32.keybd_event(0x12, 0, 0, 0)       # Alt abajo
        user32.keybd_event(0x12, 0, 2, 0)       # Alt arriba
        user32.ShowWindow(hwnd, 9)              # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
    except Exception:
        pass
