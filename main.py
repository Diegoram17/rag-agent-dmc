"""
Asegúrate de haber ejecutado scripts/build_index.py antes de correr este archivo.

Uso:
    python main.py
"""

from config.llm import get_llm
from config.settings import VECTORSTORE_DIR
from rag.vectorstore import load_vectorstore
from app.classifier import ClasificadorHibrido
from app.chatbot import ChatbotAcademico


def main() -> None:
    print("=" * 52)
    print("  AcadBot — Asistente Académico")
    print("=" * 52)

    # 1. Cargar LLM
    print("\nCargando LLM...")
    llm = get_llm()

    # 2. Cargar vectorstore desde disco
    print("Cargando índice FAISS...")
    vectorstore = load_vectorstore()

    # 3. Instanciar clasificador y chatbot
    clasificador = ClasificadorHibrido(llm=llm)
    chatbot      = ChatbotAcademico(
        vectorstore=vectorstore,
        llm=llm,
        clasificador=clasificador,
    )

    print("\nTodo listo. Escribe 'salir' para terminar.")
    print("Comandos: 'memoria' para ver historial | 'stats' para estadísticas | 'reset' para limpiar memoria")
    print("─" * 52 + "\n")

    # 4. Loop de conversación
    while True:
        try:
            pregunta = input("Tú: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nSesión interrumpida. ¡Hasta luego!")
            break

        if not pregunta:
            continue

        if pregunta.lower() in {"salir", "exit", "quit"}:
            print("AcadBot: ¡Hasta luego! Espero haberte ayudado.")
            break

        # Comandos de utilidad
        if pregunta.lower() == "memoria":
            chatbot.ver_memoria()
            continue

        if pregunta.lower() == "stats":
            chatbot.stats()
            continue

        if pregunta.lower() == "reset":
            chatbot.reset()
            print("AcadBot: Memoria reiniciada. ¿En qué puedo ayudarte?\n")
            continue

        # Respuesta del chatbot
        respuesta = chatbot.chat(pregunta)
        print(f"\nAcadBot: {respuesta}\n")


if __name__ == "__main__":
    main()