"""Mira un texto recién copiado y decide qué le sugeriría el gato.

Son reglas sencillas (no usa IA ni internet): el texto no sale del equipo hasta que tú pulsas una herramienta.
"""
import re
from dataclasses import dataclass

_WORDS = {
    "es": {"el", "la", "de", "que", "y", "en", "los", "es", "un", "una", "por", "con", "para", "se", "las", "del", "al", "no", "me", "te"},
    "en": {"the", "and", "is", "are", "to", "of", "in", "that", "it", "for", "you", "with", "this", "have", "i", "was", "on", "be", "your"},
    "fr": {"le", "les", "des", "est", "une", "et", "pour", "que", "je", "vous", "nous", "dans", "pas", "qui", "avec"},
    "de": {"der", "die", "das", "und", "ist", "nicht", "ich", "ein", "eine", "mit", "zu", "den", "für"},
}
_URL = re.compile(r"^\s*(https?://|www\.)\S+\s*$", re.I)
_EMAIL = re.compile(r"^\s*[\w.+-]+@[\w-]+\.[\w.-]+\s*$")
LONG_TEXT = 500
MIN_TEXT = 15


@dataclass
class Suggestion:
    message: str          # lo que dice el gato
    actions: list         # herramientas que ofrece: "Traducir", "Resumir", "Corregir", "Mejorar"


def detect_language(text: str) -> str:
    """Devuelve 'es', 'en', 'fr', 'de' o '' si no está claro."""
    words = re.findall(r"[a-záéíóúñüàâçèêëîïôûùßäö]+", text.lower())
    if len(words) < 4:
        return ""
    scores = {lang: sum(1 for w in words if w in vocab) for lang, vocab in _WORDS.items()}
    best = max(scores, key=scores.get)
    if scores[best] >= 2:
        return best
    # Titulares y frases cortas casi no llevan palabras de enlace: si no hay NI UNA palabra
    # en español y tampoco letras como ñ o tildes, lo más probable es que no sea español.
    if scores["es"] == 0 and not re.search(r"[áéíóúñ¿¡]", text.lower()):
        return "xx"
    return ""


def _looks_like_code(text: str) -> bool:
    symbols = sum(text.count(c) for c in "{}[]();=<>_\\/#")
    return len(text) > 0 and symbols / len(text) > 0.06


_GREETING = re.compile(r"^\s*(hola|buenas|buenos días|buenas tardes|estimad|querid|hello|hi\b|dear|bonjour|hallo)|\?\s*$", re.I)


def suggest(text: str):
    idea = _suggest(text)
    if idea is not None and "Traducir" not in idea.actions:
        # Traducir siempre está a mano, en segundo lugar
        idea.actions = [idea.actions[0], "Traducir"] + idea.actions[1:3]
    return idea


def _suggest(text: str):
    """Devuelve una Suggestion, o None si el gato no debe decir nada.

    La primera acción es la más recomendada; el resto son alternativas útiles.
    """
    text = (text or "").strip()
    if len(text) < MIN_TEXT or _URL.match(text) or _EMAIL.match(text) or _looks_like_code(text):
        return None
    lang = detect_language(text)
    if lang == "xx":
        return Suggestion("Parece que este texto no está en español. ¿Lo traduzco?",
                          ["Traducir", "Resumir", "Explicar", "Extraer"])
    if lang in ("en", "fr", "de"):
        name = {"en": "inglés", "fr": "francés", "de": "alemán"}[lang]
        return Suggestion(f"Parece que has copiado un texto en {name}. ¿Lo traduzco?",
                          ["Traducir", "Resumir", "Explicar", "Responder"])
    if len(text) >= LONG_TEXT:
        return Suggestion("Has copiado un texto largo. ¿Qué hago con él?",
                          ["Resumir", "Acortar", "Extraer", "Explicar"])
    if _GREETING.search(text):
        return Suggestion("Esto parece un mensaje. ¿Te preparo la respuesta?",
                          ["Responder", "Explicar", "Corregir", "Mejorar"])
    return Suggestion("¿Qué hago con lo que acabas de copiar?",
                      ["Corregir", "Mejorar", "Acortar", "Responder"])
