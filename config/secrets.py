"""Claves API: se guardan en el almacén de credenciales de Windows (keyring).

Nunca se escriben en archivos del proyecto ni en la base de datos.
"""
import keyring
from keyring.errors import PasswordDeleteError

SERVICE = "CLIPNOVA"
LEGACY_USER = "api_key"  # nombre que usaba la v0.6 (era una clave tipo OpenAI)


def _user(provider: str) -> str:
    return f"{provider}_api_key"


def get_key(provider: str) -> str:
    try:
        value = keyring.get_password(SERVICE, _user(provider))
        if not value and provider == "openai":
            value = keyring.get_password(SERVICE, LEGACY_USER)
        return value or ""
    except Exception:
        return ""


def save_key(provider: str, value: str) -> None:
    try:
        keyring.set_password(SERVICE, _user(provider), value)
    except Exception as exc:
        raise RuntimeError(
            f"No se pudo guardar la clave en el almacén de Windows: {exc}"
        ) from exc


def delete_key(provider: str) -> None:
    for user in (_user(provider), LEGACY_USER if provider == "openai" else None):
        if not user:
            continue
        try:
            keyring.delete_password(SERVICE, user)
        except PasswordDeleteError:
            pass
        except Exception as exc:
            raise RuntimeError(f"No se pudo borrar la clave: {exc}") from exc
