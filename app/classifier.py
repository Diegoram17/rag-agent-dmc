from langchain_google_genai import ChatGoogleGenerativeAI


# ── Palabras clave para fast-path (sin llamar al LLM) ────────────────────────

KEYWORDS_CONVERSACIONAL: dict[str, set[str]] = {
    "saludos": {
        "hola", "buenos días", "buenas tardes",
        "buenas noches", "saludos", "hey", "qué tal",
    },
    "despedidas": {
        "adiós", "chao", "bye", "hasta luego",
        "gracias", "muchas gracias", "nos vemos",
    },
    "identidad": {
        "cómo estás", "qué eres", "cómo te llamas",
        "para qué sirves", "quién eres", "cuál es tu nombre",
    },
}

KEYWORDS_RAG: set[str] = {
    "curso", "clase", "documento", "concepto", "definición",
    "ejercicio", "teoría", "tema", "contenido", "syllabus",
    "programación", "python", "datos", "arquitectura",
    "ingeniería", "algoritmo", "función", "variable",
    "correo", "email", "docente", "profesor", "créditos",
    "creditos", "horario", "sección", "codigo", "código",
    "modalidad", "evaluación", "nota", "requisito",
}

# ── Prompt para el fallback LLM ───────────────────────────────────────────────

_PROMPT_CLASIFICADOR = """\
Clasifica la intención del usuario en UNA de estas dos categorías:

  RAG          → preguntas académicas, técnicas, sobre teoría, ejercicios,
                 contenido del curso, programación, ingeniería de datos,
                 arquitectura TI.

  CONVERSACIONAL → saludos, conversación casual, despedidas, agradecimientos,
                   preguntas sobre el asistente.

IMPORTANTE: responde ÚNICAMENTE con la palabra RAG o CONVERSACIONAL.
No incluyas explicaciones, puntos ni comillas.

Pregunta del usuario: {pregunta}
"""


class ClasificadorHibrido:
    """
    Clasifica la intención del usuario en dos pasos:

    1. Fast-path por keywords → sin costo de LLM, respuesta inmediata.
    2. Fallback al LLM       → para preguntas ambiguas que no coinciden
                               con ninguna keyword.
    """

    def __init__(self, llm: ChatGoogleGenerativeAI):
        self.llm = llm

    def clasificar(self, pregunta: str) -> str:
        """
        Clasifica la pregunta del usuario.

        Args:
            pregunta: texto del usuario.

        Returns:
            "RAG" o "CONVERSACIONAL".
        """
        intencion = self._fast_path(pregunta)
        if intencion:
            return intencion

        return self._fallback_llm(pregunta)

    # ── Privados ──────────────────────────────────────────────────────────────

    def _fast_path(self, pregunta: str) -> str | None:
        """
        Detecta la intención por coincidencia de keywords.

        Returns:
            "RAG", "CONVERSACIONAL" o None si no hay coincidencia.
        """
        p = pregunta.lower().strip()

        for keywords in KEYWORDS_CONVERSACIONAL.values():
            if any(kw in p for kw in keywords):
                return "CONVERSACIONAL"

        if any(kw in p for kw in KEYWORDS_RAG):
            return "RAG"

        return None

    def _fallback_llm(self, pregunta: str) -> str:
        """
        Usa el LLM para clasificar preguntas ambiguas.

        Returns:
            "RAG" o "CONVERSACIONAL". Por defecto "RAG" si la respuesta
            del LLM no es reconocida.
        """
        prompt  = _PROMPT_CLASIFICADOR.format(pregunta=pregunta)
        respuesta = self.llm.invoke(prompt).content.strip().upper()
        respuesta = respuesta.replace('"', "").replace("'", "")

        if "CONVERSACIONAL" in respuesta:
            return "CONVERSACIONAL"

        return "RAG"  # default seguro: mejor buscar en docs que ignorar