from functools import wraps

# ── Palabras que activan el guardrail ─────────────────────────────────────────
PALABRAS_PROHIBIDAS: set[str] = {
    # Humor / entretenimiento
    "chiste", "broma", "joke", "anécdota", "cuento",
    "diversión", "entretenimiento",
    # Chismes / rumores
    "chismes", "gossip", "rumor", "escándalo",
    # Temas fuera del ámbito académico
    "política", "deporte", "celebridad", "famoso",
    "música", "película", "serie", "juego", "videojuego",
    "hobby", "pasatiempo", "noticia",
}

RESPUESTA_FUERA_DE_AMBITO = (
    "Lo siento, solo puedo responder preguntas relacionadas "
    "con el contenido académico de los cursos. "
    "¿En qué tema del curso puedo ayudarte?"
)


def check(func):
    """
    Decorador que valida la pregunta del usuario antes de procesarla.
    Si contiene palabras fuera del ámbito académico, retorna un mensaje
    de rechazo sin invocar el LLM.

    Uso:
        @check
        def chat(self, pregunta: str) -> str:
            ...
    """
    @wraps(func)
    def wrapper(self, pregunta: str, *args, **kwargs) -> str:
        pregunta_lower = pregunta.lower()
        for palabra in PALABRAS_PROHIBIDAS:
            if palabra in pregunta_lower:
                return RESPUESTA_FUERA_DE_AMBITO
        return func(self, pregunta, *args, **kwargs)

    return wrapper