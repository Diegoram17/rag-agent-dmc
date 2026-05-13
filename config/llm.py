from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import (
    GOOGLE_API_KEY,
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
)
 
def get_llm() -> ChatGoogleGenerativeAI:
    """
    Devuelve una instancia del LLM configurada con los parámetros de settings.py.
    Llama a esta función una sola vez y pasa el objeto a quien lo necesite.
    """
    if not GOOGLE_API_KEY:
        raise EnvironmentError(
            "GOOGLE_API_KEY no encontrada. "
            "Verifica que esté definida en tu archivo .env"
        )
 
    return ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=LLM_TEMPERATURE,
        max_output_tokens=LLM_MAX_TOKENS,
    )