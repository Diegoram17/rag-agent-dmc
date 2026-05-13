from langchain_core.messages import HumanMessage, AIMessage
from config.settings import MAX_HISTORY_MESSAGES


class MemoriaConversacional:
    """
    Gestiona el historial de la conversación con un límite máximo de mensajes.

    El historial se mantiene como lista de HumanMessage / AIMessage de LangChain,
    lo que facilita pasarlo directamente a cadenas o prompts si se necesita en el futuro.
    """

    def __init__(self, max_mensajes: int = MAX_HISTORY_MESSAGES):
        self._historial: list[HumanMessage | AIMessage] = []
        self.max_mensajes = max_mensajes

    # ── Escritura ─────────────────────────────────────────────────────────────

    def agregar(self, pregunta: str, respuesta: str) -> None:
        """
        Registra un intercambio completo (usuario + asistente).

        Args:
            pregunta : mensaje del usuario.
            respuesta: respuesta generada por el LLM.
        """
        self._historial.append(HumanMessage(content=pregunta))
        self._historial.append(AIMessage(content=respuesta))
        self._recortar()

    def limpiar(self) -> None:
        """Reinicia el historial por completo."""
        self._historial.clear()
        print("Memoria reiniciada.")

    # ── Lectura ───────────────────────────────────────────────────────────────

    def como_texto(self) -> str:
        """
        Devuelve el historial formateado como string para inyectar en un prompt.

        Returns:
            String con el formato:
                Usuario: ...
                Asistente: ...
            O "Sin conversación previa." si el historial está vacío.
        """
        if not self._historial:
            return "Sin conversación previa."

        lines = []
        for msg in self._historial:
            if isinstance(msg, HumanMessage):
                lines.append(f"Usuario: {msg.content}")
            else:
                lines.append(f"Asistente: {msg.content}")

        return "\n".join(lines)

    def como_lista(self) -> list[HumanMessage | AIMessage]:
        """
        Devuelve el historial como lista de mensajes LangChain.
        Útil si en el futuro migras a una cadena conversacional.
        """
        return list(self._historial)

    # ── Propiedades ───────────────────────────────────────────────────────────

    @property
    def num_intercambios(self) -> int:
        """Número de intercambios completos (pares usuario/asistente)."""
        return len(self._historial) // 2

    @property
    def vacia(self) -> bool:
        return len(self._historial) == 0

    # ── Debug ─────────────────────────────────────────────────────────────────

    def imprimir(self) -> None:
        """Imprime el historial formateado en consola."""
        print("\n── Historial de conversación ──────────────────────")
        if self.vacia:
            print("  (vacío)")
        else:
            for msg in self._historial:
                if isinstance(msg, HumanMessage):
                    print(f"  👤 {msg.content}")
                else:
                    print(f"  🤖 {msg.content}")
                    print("  " + "─" * 46)
        print("───────────────────────────────────────────────────\n")

    # ── Privado ───────────────────────────────────────────────────────────────

    def _recortar(self) -> None:
        """Mantiene el historial dentro del límite configurado."""
        limite = self.max_mensajes * 2  # cada intercambio = 2 mensajes
        if len(self._historial) > limite:
            self._historial = self._historial[-limite:]