from ai.base import AIError, BaseProvider
from config import secrets
from config.settings import get_provider_setting


class OpenAIProvider(BaseProvider):
    """OpenAI y cualquier servicio compatible con 'Chat Completions'."""

    id = "openai"
    label = "ChatGPT (OpenAI)"

    def complete(self, system: str, text: str) -> str:
        key = secrets.get_key(self.id)
        if not key:
            raise AIError("Falta la clave de OpenAI. Ábrela en Ajustes → IA / Clave API.")
        base = get_provider_setting("openai_url").rstrip("/")
        data = self.post_json(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            payload={
                "model": get_provider_setting("openai_model"),
                "temperature": 0.3,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": text},
                ],
            },
            who="OpenAI",
        )
        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise AIError("OpenAI devolvió una respuesta inesperada.") from exc
