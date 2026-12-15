"""Contrato común de todos los proveedores de IA."""
from abc import ABC, abstractmethod

import requests


class AIError(Exception):
    """Error con un mensaje pensado para mostrarse tal cual al usuario."""


class BaseProvider(ABC):
    id = ""
    label = ""
    needs_key = True

    @abstractmethod
    def complete(self, system: str, text: str) -> str:
        """Envía las instrucciones y el texto, y devuelve la respuesta."""

    def test(self) -> str:
        """Prueba rápida de conexión. Devuelve un mensaje de éxito o lanza AIError."""
        answer = self.complete("Responde únicamente con la palabra: OK", "Prueba de conexión")
        return f"Conexión correcta ({self.label}). Respuesta: {answer[:40]}"

    # --- utilidades compartidas -------------------------------------------------
    @staticmethod
    def post_json(url: str, *, headers=None, payload=None, timeout=90, who="el servicio"):
        """POST con JSON y errores traducidos a mensajes comprensibles."""
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        except requests.ConnectionError as exc:
            raise AIError(f"No hay conexión con {who}. Revisa internet o la dirección.") from exc
        except requests.Timeout as exc:
            raise AIError(f"{who.capitalize()} tardó demasiado en responder.") from exc
        except requests.RequestException as exc:
            raise AIError(f"Fallo de red con {who}: {exc}") from exc

        if response.status_code >= 400:
            detail = ""
            try:
                body = response.json()
                err = body.get("error", body)
                detail = err.get("message", "") if isinstance(err, dict) else str(err)
            except ValueError:
                pass
            if response.status_code in (401, 403):
                raise AIError(f"{who.capitalize()} rechazó la clave API. Comprueba que sea correcta.")
            if response.status_code == 404:
                raise AIError(detail or f"{who.capitalize()} no encontró el modelo indicado.")
            if response.status_code == 429 and any(w in detail.lower() for w in ("credit", "quota", "billing")):
                raise AIError(f"Tu cuenta de {who} no tiene saldo o ha superado su cuota. "
                              "Revisa la facturación de tu cuenta o prueba con otra IA en Ajustes.")
            if response.status_code == 429:
                raise AIError(detail or f"Demasiadas peticiones o saldo agotado en {who}.")
            raise AIError(detail or f"Error {response.status_code} de {who}.")
        try:
            return response.json()
        except ValueError as exc:
            raise AIError(f"Respuesta no válida de {who}.") from exc
