from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QSizePolicy, QToolButton

from ui.icons import tile_icon
from ui.styles import TONES


class ToolButton(QToolButton):
    """Ficha de herramienta: icono de color arriba y nombre debajo."""

    def __init__(self, action: str, icon_name: str, parent=None):
        super().__init__(parent)
        self.action = action
        fg, bg = TONES[icon_name]
        self.setObjectName("tile")
        self.setText(action)
        self.setIcon(tile_icon(icon_name, fg, bg, 26))
        self.setIconSize(QSize(26, 26))
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setToolTip(action)
