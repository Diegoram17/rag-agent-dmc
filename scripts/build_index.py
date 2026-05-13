"""
build_index.py
──────────────
Script de construcción del índice vectorial FAISS.
Ejecutar UNA VEZ antes de arrancar el chatbot, y cada vez
que agregues o modifiques PDFs en data/raw/.

Uso:
    python scripts/build_index.py
"""

import sys
from pathlib import Path

# Permite importar los módulos del proyecto desde cualquier ubicación
sys.path.append(str(Path(__file__).resolve().parent.parent))

from rag.loader import load_pdfs
from rag.chunker import split_documents
from rag.vectorstore import build_vectorstore


def main() -> None:
    print("=" * 52)
    print("  Construcción del índice FAISS")
    print("=" * 52)

    # 1. Cargar PDFs
    print("\n[1/3] Cargando PDFs...")
    documents = load_pdfs()

    # 2. Dividir en chunks
    print("\n[2/3] Dividiendo en chunks...")
    chunks = split_documents(documents)

    # 3. Construir y persistir el vectorstore
    print("\n[3/3] Construyendo índice FAISS...")
    build_vectorstore(chunks)

    print("\n" + "=" * 52)
    print("  Índice construido correctamente.")
    print("  Ya puedes ejecutar: python main.py")
    print("=" * 52)


if __name__ == "__main__":
    main()