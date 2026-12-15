"""Instrucciones que se envían a la IA para cada herramienta."""

ACTIONS = ("Traducir", "Resumir", "Corregir", "Mejorar")
EXTRA_ACTIONS = ("Responder", "Explicar", "Acortar", "Extraer")

TARGET_LANGUAGES = (
    "Español", "Inglés", "Francés", "Alemán", "Italiano", "Portugués", "Catalán",
)

_BASE = {
    "Resumir": (
        "Resume el siguiente texto con claridad, conservando las ideas principales "
        "y sin inventar información. Responde en el mismo idioma del texto."
    ),
    "Corregir": (
        "Corrige ortografía, gramática y puntuación del siguiente texto. Mantén el "
        "estilo, el significado y el idioma. Devuelve solo el texto corregido."
    ),
    "Mejorar": (
        "Reescribe el siguiente texto para que sea más claro, natural y profesional, "
        "sin cambiar su significado ni su idioma. Devuelve solo el texto reescrito."
    ),
    "Responder": (
        "El siguiente texto es un mensaje que he recibido (correo, chat, comentario...). "
        "Redacta una respuesta educada, clara y breve, en el mismo idioma del mensaje. "
        "No inventes datos que yo no sepa (fechas, precios, compromisos): si hacen falta, "
        "deja un hueco entre corchetes como [fecha]. Devuelve solo la respuesta."
    ),
    "Explicar": (
        "Explica el siguiente texto con palabras muy sencillas, como si se lo contaras a "
        "alguien sin conocimientos del tema. Si hay términos difíciles, aclara qué significan. "
        "Responde en el mismo idioma del texto."
    ),
    "Acortar": (
        "Reescribe el siguiente texto en una versión mucho más corta (aproximadamente la "
        "mitad), conservando lo esencial y el tono. Mismo idioma. Devuelve solo el texto."
    ),
    "Extraer": (
        "Del siguiente texto, extrae en una lista con viñetas los datos importantes: fechas, "
        "horas, nombres, teléfonos, correos, enlaces, importes y tareas por hacer. Agrúpalos "
        "con títulos cortos. No inventes nada; si no hay datos, dilo. Mismo idioma del texto."
    ),
}


def build_system_prompt(action: str, target_language: str = "Español",
                        custom_instructions: str = "") -> str:
    if action == "Traducir":
        prompt = (
            f"Traduce el siguiente texto al idioma {target_language}. Conserva el "
            "significado, el tono y el formato. Devuelve solo la traducción."
        )
    elif action in _BASE:
        prompt = _BASE[action]
    else:
        raise ValueError(f"Acción no válida: {action}")
    extra = custom_instructions.strip()
    if extra:
        prompt += f"\n\nInstrucciones adicionales del usuario: {extra}"
    return prompt
