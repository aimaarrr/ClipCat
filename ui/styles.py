"""Identidad visual de CLIPCAT: negro azulado + morado (paleta del kit de marca).

Poppins (marca y títulos) + Lato (texto). El morado solo para lo importante:
acciones, números de paso y detalles; todo lo demás es negro y azul muy oscuro.
"""
from pathlib import Path

from ui.fonts import BODY_FAMILY, DISPLAY_FAMILY
from ui.icons import save_check, save_chevron

# --- paleta de marca ---
BG = "#0B0D16"
CARD = "#171A2B"
CARD_BORDER = "#2A2E48"
FIELD = "#0F1120"
FIELD_BORDER = "#363B5C"
TEXT = "#F1F2FA"
MUTED = "#9AA0BD"
DISABLED = "#5E637F"

ACCENT = "#7C5CFF"
ACCENT_HOVER = "#9277FF"
ACCENT_PRESSED = "#6A47F0"
ACCENT_TEXT = "#B9A6FF"     # morado claro para texto sobre fondo oscuro
ACCENT_SOFT = "#1E1A3A"     # fondo morado muy suave
INK = "#FFFFFF"             # texto sobre el color de acento

# icono de cada herramienta: (símbolo, fondo suave) — todas en la misma familia
TONES = {name: (ACCENT_TEXT, ACCENT_SOFT) for name in ("translate", "summarize", "correct", "improve", "reply", "explain", "shorten", "extract")}

_ASSETS = Path.home() / ".clipnova" / "assets"


def _assets() -> dict:
    """Dibuja la marca ✓ y la flechita una vez y devuelve sus rutas para el QSS."""
    _ASSETS.mkdir(parents=True, exist_ok=True)
    check, chevron, chevron_off = (_ASSETS / n for n in ("check.png", "chevron.png", "chevron_off.png"))
    save_check(check, color=INK)
    save_chevron(chevron, color=MUTED)
    save_chevron(chevron_off, color=DISABLED)
    return {"check": check.as_posix(), "chevron": chevron.as_posix(), "chevron_off": chevron_off.as_posix()}


def build_style() -> str:
    a = _assets()
    body = f"'{BODY_FAMILY}', 'Segoe UI', 'Noto Sans', sans-serif"
    display = f"'{DISPLAY_FAMILY}', 'Segoe UI', 'Noto Sans', sans-serif"
    return f"""
QWidget {{
    background: {BG};
    color: {TEXT};
    font-family: {body};
    font-size: 9pt;
}}
QDialog, QMainWindow {{ background: {BG}; }}
QToolTip {{ background: #1B1F36; color: {TEXT}; border: 1px solid {ACCENT}; padding: 5px 7px; }}
QLabel {{ background: transparent; }}

/* ---- cabecera de marca ---- */
QFrame#banner {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0A0B14, stop:1 #1B1442);
    border: 0; border-bottom: 1px solid #4B3A9A;
}}
QFrame#banner QLabel {{ background: transparent; color: {TEXT}; }}
QLabel#brand {{ font-family: {display}; font-size: 16pt; font-weight: 700; letter-spacing: 2px; }}
QFrame#banner QLabel#tagline {{ color: {ACCENT_TEXT}; font-size: 7pt; letter-spacing: 3px; font-weight: 700; }}
QFrame#banner QLabel#bannertitle {{ font-family: {display}; font-size: 13pt; font-weight: 700; letter-spacing: 1px; }}
QFrame#banner QLabel#bannersub {{ color: {MUTED}; font-size: 8pt; letter-spacing: 1px; }}
QFrame#banner QLabel#pill {{
    color: {ACCENT_TEXT}; border: 1px solid #4B3A9A; border-radius: 12px; padding: 0 10px;
    font-size: 8pt; font-weight: 700; background: rgba(124,92,255,0.08);
}}
QPushButton#ghost {{
    background: transparent; border: 1px solid #3B3278; border-radius: 10px; padding: 0;
}}
QPushButton#ghost:hover {{ background: rgba(124,92,255,0.14); border-color: {ACCENT}; }}
QPushButton#ghost:pressed {{ background: rgba(124,92,255,0.26); }}

/* ---- tarjetas ---- */
QFrame#card {{ background: {CARD}; border: 1px solid {CARD_BORDER}; border-radius: 12px; }}
QFrame#card QLabel, QFrame#card QCheckBox, QWidget#row {{ background: transparent; }}
QLabel#cardtitle {{ font-family: {display}; font-size: 10.5pt; font-weight: 600; color: {TEXT}; letter-spacing: 0.5px; }}
QFrame#card QLabel#badge {{
    background: transparent; color: {ACCENT_TEXT}; border: 1px solid {ACCENT}; border-radius: 10px;
    font-size: 8pt; font-weight: 700;
    min-width: 20px; max-width: 20px; min-height: 20px; max-height: 20px; qproperty-alignment: AlignCenter;
}}
QLabel#groupname {{ color: {MUTED}; font-size: 7pt; font-weight: 700; letter-spacing: 2px; }}
QLabel#section {{ color: {ACCENT_TEXT}; font-size: 8.5pt; font-weight: 700; letter-spacing: 2px; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#counter {{ color: {MUTED}; font-size: 8.5pt; }}
QLabel#fieldlabel {{ color: {TEXT}; }}
QLabel#fieldlabel:disabled {{ color: {DISABLED}; }}
QFrame#card QLabel#tag, QLabel#tag {{
    color: {ACCENT_TEXT}; border: 1px solid #4B3A9A; border-radius: 4px; padding: 0 6px;
    font-size: 7pt; font-weight: 700; letter-spacing: 1px;
}}
QLabel#status {{ color: {MUTED}; }}
QLabel#status[kind="ok"] {{ color: #8BDB9E; }}
QLabel#status[kind="busy"] {{ color: {ACCENT_TEXT}; }}
QLabel#status[kind="error"] {{ color: #FF8A80; }}

QFrame#line {{ background: {CARD_BORDER}; border: 0; max-height: 1px; min-height: 1px; }}

/* ---- campos ---- */
QTextEdit, QPlainTextEdit, QLineEdit, QListWidget, QComboBox {{
    background: {FIELD}; color: {TEXT}; border: 1px solid {FIELD_BORDER};
    border-radius: 8px; padding: 6px 9px; selection-background-color: {ACCENT}; selection-color: {INK};
}}
QTextEdit:focus, QLineEdit:focus, QComboBox:focus {{ border: 1px solid {ACCENT}; }}
QLineEdit:disabled, QComboBox:disabled {{ color: {DISABLED}; background: #10121F; border-color: #23273F; }}
QComboBox::drop-down {{ border: 0; width: 26px; subcontrol-origin: padding; subcontrol-position: center right; }}
QComboBox::down-arrow {{ image: url({a['chevron']}); width: 12px; height: 12px; }}
QComboBox::down-arrow:disabled {{ image: url({a['chevron_off']}); }}
QComboBox QAbstractItemView {{
    background: #14172A; color: {TEXT}; border: 1px solid {FIELD_BORDER};
    selection-background-color: {ACCENT}; selection-color: {INK}; outline: 0;
}}
QListWidget {{ padding: 3px; }}
QListWidget::item {{ padding: 5px 6px; border-radius: 6px; }}
QListWidget::item:hover {{ background: #1B1F36; }}
QListWidget::item:selected {{ background: {ACCENT}; color: {INK}; }}
QScrollArea {{ background: transparent; border: 0; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #3A3F63; border-radius: 4px; min-height: 24px; }}
QScrollBar::handle:vertical:hover {{ background: {ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

/* ---- botones ---- */
QPushButton {{
    background: {ACCENT}; color: {INK}; border: 1px solid {ACCENT};
    border-radius: 9px; padding: 7px 16px; font-weight: 700;
}}
QPushButton:hover {{ background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER}; }}
QPushButton:pressed {{ background: {ACCENT_PRESSED}; border-color: {ACCENT_PRESSED}; }}
QPushButton:disabled {{ background: #181B30; color: {DISABLED}; border-color: #262A45; }}
QPushButton#secondary {{ background: transparent; color: {TEXT}; border: 1px solid #3E4366; font-weight: 700; }}
QPushButton#secondary:hover {{ border-color: {ACCENT}; color: {ACCENT_TEXT}; background: rgba(124,92,255,0.08); }}
QPushButton#secondary:pressed {{ background: rgba(124,92,255,0.18); }}
QPushButton#danger {{ background: rgba(255,90,80,0.10); color: #FF8A80; border: 1px solid #6B2E2A; font-weight: 700; }}
QPushButton#danger:hover {{ background: rgba(255,90,80,0.20); }}
QPushButton#iconbtn {{ background: transparent; border: 1px solid #3E4366; border-radius: 9px; padding: 0; }}
QPushButton#iconbtn:hover {{ border-color: {ACCENT}; background: rgba(124,92,255,0.10); }}
QPushButton#iconbtn:checked {{ border-color: {ACCENT}; background: rgba(124,92,255,0.20); }}
QPushButton#chip {{
    background: transparent; color: {TEXT}; border: 1px solid #3E4366; border-radius: 8px;
    padding: 3px 9px; font-size: 8.5pt; font-weight: 700;
}}
QPushButton#chip:hover {{ border-color: {ACCENT}; color: {ACCENT_TEXT}; }}
QPushButton#chip:pressed {{ background: rgba(124,92,255,0.18); }}
QPushButton#chipprimary {{
    background: {ACCENT}; color: {INK}; border: 1px solid {ACCENT}; border-radius: 8px;
    padding: 3px 11px; font-size: 8.5pt; font-weight: 700;
}}
QPushButton#chipprimary:hover {{ background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER}; }}
QPushButton#chipprimary:pressed {{ background: {ACCENT_PRESSED}; }}

/* ---- fichas de herramienta ---- */
QToolButton#tile {{
    background: #101324; color: {TEXT}; border: 1px solid #2F3452; border-radius: 12px;
    padding: 5px 2px 4px 2px; font-size: 8pt; font-weight: 700; letter-spacing: 0.5px; min-height: 46px;
}}
QToolButton#tile:hover {{ background: {ACCENT_SOFT}; border: 1px solid {ACCENT}; color: {ACCENT_TEXT}; }}
QToolButton#tile:pressed {{ background: #2A2452; border: 1px solid {ACCENT_PRESSED}; padding-top: 7px; }}
QToolButton#tile:disabled {{ background: #10121F; color: {DISABLED}; border: 1px solid #23273F; }}

/* ---- casillas ---- */
QCheckBox {{ spacing: 9px; background: transparent; }}
QCheckBox:disabled {{ color: {DISABLED}; }}
QCheckBox::indicator {{ width: 17px; height: 17px; border: 1.5px solid #6A7094; border-radius: 5px; background: {FIELD}; }}
QCheckBox::indicator:hover {{ border-color: {ACCENT}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border: 1.5px solid {ACCENT}; image: url({a['check']}); }}
QCheckBox::indicator:disabled {{ background: #10121F; border-color: #2E3350; }}
QCheckBox::indicator:checked:disabled {{ background: #4B3A9A; border-color: #4B3A9A; }}

/* ---- pestañas ---- */
QTabWidget::pane {{ border: 0; background: {BG}; }}
QTabBar {{ background: {BG}; qproperty-drawBase: 0; }}
QTabBar::tab {{
    background: transparent; color: {MUTED}; padding: 10px 12px; margin-right: 2px;
    border-bottom: 2px solid transparent; font-size: 9.5pt; font-weight: 700;
}}
QTabBar::tab:hover {{ color: {TEXT}; }}
QTabBar::tab:selected {{ color: {ACCENT_TEXT}; border-bottom: 2px solid {ACCENT}; }}
"""
