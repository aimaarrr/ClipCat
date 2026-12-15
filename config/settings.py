"""Ajustes de CLIPCAT.

Los ajustes se guardan con QSettings (en Windows, en el registro del sistema).
IMPORTANTE: en Windows QSettings devuelve los "sí/no" como texto ("true"/"false"),
por eso se usan siempre get_bool() y get_int() en lugar de leer el valor a pelo.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from PySide6.QtCore import QSettings

BRAND = "CLIPCAT"            # nombre que ve el usuario
# Identificadores internos: NO se cambian para no perder la clave API, los ajustes ni el historial
APP_NAME = "CLIPNOVA"
APP_VERSION = "1.0.0"
ORGANIZATION = "CLIPNOVA"
AUTHOR_NAME = "Aimar Canino Almeida"
GITHUB_URL = "https://github.com/aimaarrr"
GITHUB_REPO_URL = "https://github.com/aimaarrr/ClipCat"
LINKEDIN_URL = "https://www.linkedin.com/in/aimar-canino-almeida-09134a31a/"
HOTKEY_DEFAULT = "ctrl+shift+space"

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DB_PATH = Path.home() / ".clipnova" / "history.db"

_qsettings = QSettings(ORGANIZATION, APP_NAME)

# Valores iniciales de cada proveedor (se pueden cambiar desde Ajustes o .env).
DEFAULTS = {
    "provider": os.getenv("AI_PROVIDER", "openai").lower(),
    "openai_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
    "openai_model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    "gemini_model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
}


def get_str(key: str, default: str = "") -> str:
    value = _qsettings.value(key, default)
    return default if value is None else str(value)


def get_bool(key: str, default: bool = False) -> bool:
    value = _qsettings.value(key, default)
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes", "si", "sí")
    return bool(value)


def get_int(key: str, default: int = 0) -> int:
    try:
        return int(_qsettings.value(key, default))
    except (TypeError, ValueError):
        return default


def set_value(key: str, value) -> None:
    _qsettings.setValue(key, value)
    _qsettings.sync()


def get_provider_setting(key: str) -> str:
    """Lee un ajuste de proveedor usando el valor inicial si todavía no se guardó."""
    return get_str(key, DEFAULTS.get(key, ""))
