from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from config.settings import EMBEDDING_MODEL, VECTORSTORE_DIR, RETRIEVER_K, RELEVANCE_THRESHOLD


def _get_embedding_model() -> HuggingFaceEmbeddings:
    """Instancia el modelo de embeddings."""
    print(f"Cargando modelo de embeddings: {EMBEDDING_MODEL}")
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def build_vectorstore(chunks: list[Document]) -> FAISS:
    """
    Crea un vectorstore FAISS desde una lista de chunks y lo persiste en disco.

    Args:
        chunks: lista de Documents fragmentados por chunker.py

    Returns:
        Instancia de FAISS lista para búsquedas.

    Raises:
        ValueError: si la lista de chunks está vacía.
    """
    if not chunks:
        raise ValueError(
            "La lista de chunks está vacía. "
            "Verifica que chunker.py haya procesado los documentos correctamente."
        )

    embedding_model = _get_embedding_model()

    print("Construyendo índice FAISS...")
    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model,
    )

    # Persistir en disco
    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(VECTORSTORE_DIR))
    print(f"Índice guardado en: {VECTORSTORE_DIR}")

    return vectorstore


def load_vectorstore() -> FAISS:
    """
    Carga el índice FAISS desde disco.

    Returns:
        Instancia de FAISS lista para búsquedas.

    Raises:
        FileNotFoundError: si el índice no existe en disco.
    """
    if not VECTORSTORE_DIR.exists() or not any(VECTORSTORE_DIR.iterdir()):
        raise FileNotFoundError(
            f"No se encontró el índice FAISS en: {VECTORSTORE_DIR}\n"
            "Ejecuta primero: python scripts/build_index.py"
        )

    embedding_model = _get_embedding_model()

    print(f"Cargando índice FAISS desde: {VECTORSTORE_DIR}")
    vectorstore = FAISS.load_local(
        str(VECTORSTORE_DIR),
        embeddings=embedding_model,
        allow_dangerous_deserialization=True,
    )
    print("Índice cargado correctamente.")

    return vectorstore


def search(vectorstore: FAISS, query: str) -> list[Document]:
    """
    Busca chunks relevantes para una query aplicando el umbral de relevancia.

    Args:
        vectorstore: índice FAISS ya cargado.
        query: pregunta del usuario.

    Returns:
        Lista de Documents que superan el umbral de relevancia.
        Lista vacía si ninguno es suficientemente relevante.
    """
    results = vectorstore.similarity_search_with_score(query, k=RETRIEVER_K)

    docs_relevantes = [
        doc for doc, score in results
        if score > RELEVANCE_THRESHOLD
    ]

    if not docs_relevantes:
        pass

    return docs_relevantes