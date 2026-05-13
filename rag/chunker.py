from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP


def split_documents(documents: list[Document]) -> list[Document]:
    """
    Divide una lista de Documents en chunks más pequeños.

    Args:
        documents: lista de Documents cargados por loader.py

    Returns:
        Lista de Documents fragmentados listos para embedir.

    Raises:
        ValueError: si la lista de documentos está vacía.
    """
    if not documents:
        raise ValueError(
            "La lista de documentos está vacía. "
            "Verifica que loader.py haya cargado los PDFs correctamente."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    total_chars = sum(len(c.page_content) for c in chunks)
    avg_chars   = total_chars // len(chunks) if chunks else 0

    print(f"Total de chunks         : {len(chunks)}")
    print(f"Promedio de caracteres  : {avg_chars}")
    print(f"Config usada            : chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP}")

    return chunks