"""Tipografías incluidas con la app (licencia SIL Open Font License, ver ui/assets/fonts).

Poppins: sans geométrica para la marca y los títulos.  Lato: texto de interfaz.
Así CLIPCAT se ve igual en cualquier PC, tenga o no esas fuentes instaladas.
"""
from pathlib import Path

from PySide6.QtGui import QFontDatabase

FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"
DISPLAY_FAMILY = "Poppins"
BODY_FAMILY = "Lato"


def load_fonts() -> list[str]:
    """Registra las fuentes en Qt. Devuelve las familias cargadas (vacío si faltan archivos)."""
    families = []
    for ttf in sorted(FONT_DIR.glob("*.ttf")):
        font_id = QFontDatabase.addApplicationFont(str(ttf))
        if font_id >= 0:
            families.extend(QFontDatabase.applicationFontFamilies(font_id))
    return sorted(set(families))
