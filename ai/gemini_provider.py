from ai.base import AIError, BaseProvider
from config import secrets
from config.settings import get_provider_setting

API_BASE = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider(BaseProvider):
    """Gemini (Google). La clave gratuita se crea en https://aistudio.google.com/apikey"""

    id = "gemini"
    label = "Gemini (Google)"

    def complete(self, system: str, text: str) -> str:
        key = secrets.get_key(self.id)
        if not key:
            raise AIError("Falta la clave de Gemini. Ábrela en Ajustes → IA / Clave API.")
        model = get_provider_setting("gemini_model")
        try:
            data = self.post_json(
                f"{API_BASE}/models/{model}:generateContent",
                headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                payload={
                    "systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"role": "user", "parts": [{"text": text}]}],
                    "generationConfig": {"temperature": 0.3},
                },
                who="Gemini",
            )
        except AIError as exc:
            if "API key" in str(exc):
                raise AIError("Gemini rechazó la clave API. Comprueba que sea correcta.") from exc
            raise
        try:
            parts = data["candidates"][0]["content"]["parts"]
            answer = "".join(part.get("text", "") for part in parts).strip()
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            reason = ""
            if isinstance(data, dict):
                reason = (data.get("promptFeedback") or {}).get("blockReason", "")
            if reason:
                raise AIError(f"Gemini no quiso responder a este texto ({reason}).") from exc
            raise AIError("Gemini devolvió una respuesta inesperada.") from exc
        if not answer:
            raise AIError("Gemini no devolvió texto.")
        return answer
