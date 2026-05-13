from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI

from app.guardrails import check
from app.memory import MemoriaConversacional
from app.classifier import ClasificadorHibrido
from rag.vectorstore import search

# Los prompts los importas desde tu carpeta prompts/ existente
from prompts.rag_prompt import PROMPT_RAG
from prompts.conversational_prompt import PROMPT_CONVERSACIONAL
from prompts.fallback_prompt import PROMPT_FALLBACK

class ChatbotAcademico:
    """
    Chatbot académico con tres rutas de respuesta:

    1. CONVERSACIONAL → saludos, preguntas sobre el asistente, despedidas.
    2. RAG            → pregunta académica con contexto encontrado en los docs.
    3. FALLBACK       → pregunta académica sin contexto relevante en los docs.

    El decorador @check bloquea preguntas fuera del ámbito antes de
    llegar a cualquiera de las tres rutas.
    """

    def __init__(
        self,
        vectorstore: FAISS,
        llm: ChatGoogleGenerativeAI,
        clasificador: ClasificadorHibrido,
    ):
        self.vectorstore  = vectorstore
        self.llm          = llm
        self.clasificador = clasificador
        self.memoria      = MemoriaConversacional()
        self.num_interacciones = 0

    # ── Punto de entrada principal ────────────────────────────────────────────

    @check
    def chat(self, pregunta: str) -> str:
        """
        Procesa la pregunta del usuario y devuelve una respuesta.

        Args:
            pregunta: texto del usuario.

        Returns:
            Respuesta generada por el LLM.
        """
        self.num_interacciones += 1
        historial = self.memoria.como_texto()

        intencion = self.clasificador.clasificar(pregunta)

        if intencion == "CONVERSACIONAL":
            respuesta = self._ruta_conversacional(pregunta, historial)
        else:
            respuesta = self._ruta_rag(pregunta, historial)

        self.memoria.agregar(pregunta, respuesta)
        return respuesta

    # ── Rutas internas ────────────────────────────────────────────────────────

    def _ruta_conversacional(self, pregunta: str, historial: str) -> str:
        """Ruta para saludos, despedidas y preguntas sobre el asistente."""
        prompt = PROMPT_CONVERSACIONAL.format(
            historial=historial,
            pregunta=pregunta,
        )
        return self.llm.invoke(prompt).content

    def _ruta_rag(self, pregunta: str, historial: str) -> str:
        """
        Ruta académica. Busca en el vectorstore y decide entre
        respuesta con contexto (RAG) o fallback amigable.
        """
        docs_relevantes = search(self.vectorstore, pregunta)

        if docs_relevantes:
            return self._responder_con_contexto(pregunta, historial, docs_relevantes)
        else:
            return self._responder_sin_contexto(pregunta, historial)

    def _responder_con_contexto(
        self,
        pregunta: str,
        historial: str,
        docs: list,
    ) -> str:
        """RAG clásico: responde usando los chunks recuperados."""
        contexto = "\n\n".join(doc.page_content for doc in docs)
        prompt = PROMPT_RAG.format(
            contexto=contexto,
            historial=historial,
            pregunta=pregunta,
        )
        return self.llm.invoke(prompt).content

    def _responder_sin_contexto(self, pregunta: str, historial: str) -> str:
        """
        Fallback amigable: el clasificador dijo RAG pero no hubo
        chunks relevantes. Responde con calidez en lugar de un
        mensaje frío de 'no encontré información'.
        """
        prompt = PROMPT_FALLBACK.format(
            historial=historial,
            pregunta=pregunta,
        )
        return self.llm.invoke(prompt).content

    # ── Utilidades ────────────────────────────────────────────────────────────

    def reset(self) -> None:
        """Reinicia la memoria y el contador de interacciones."""
        self.memoria.limpiar()
        self.num_interacciones = 0

    def stats(self) -> None:
        """Muestra estadísticas básicas de la sesión."""
        print(f"Interacciones : {self.num_interacciones}")
        print(f"En memoria    : {self.memoria.num_intercambios} intercambios")

    def ver_memoria(self) -> None:
        """Imprime el historial completo de la sesión."""
        self.memoria.imprimir()