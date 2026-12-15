"""Elige el proveedor activo y ejecuta una herramienta con él."""
from ai.base import AIError, BaseProvider
from ai.gemini_provider import GeminiProvider
from ai.openai_provider import OpenAIProvider
from ai.prompts import build_system_prompt
from config.settings import get_provider_setting, get_str

PROVIDERS: dict[str, type[BaseProvider]] = {
    "openai": OpenAIProvider,
    "gemini": GeminiProvider,
}


def get_provider(provider_id: str | None = None) -> BaseProvider:
    pid = (provider_id or get_provider_setting("provider")).lower()
    # Ids antiguos (v0.6 «api»; Claude y Ollama se retiraron en la v1.0) → ChatGPT.
    pid = "openai" if pid in ("api", "claude", "ollama") else pid
    if pid not in PROVIDERS:
        raise AIError("Proveedor de IA no válido. Elige uno en Ajustes → IA / Clave API.")
    return PROVIDERS[pid]()


def run_action(action: str, text: str) -> str:
    system = build_system_prompt(
        action,
        target_language=get_str("target_language", "Español"),
        custom_instructions=get_str("custom_instructions", ""),
    )
    result = get_provider().complete(system, text)
    if not result:
        raise AIError("La IA no devolvió ningún texto. Inténtalo de nuevo.")
    return result
