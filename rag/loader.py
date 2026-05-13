from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from config.settings import PDF_DIR
 
 
def load_pdfs(pdf_dir: Path = PDF_DIR) -> list[Document]:
    """
    Carga todos los PDFs encontrados en pdf_dir y devuelve
    una lista de Documents de LangChain.
 
    Args:
        pdf_dir: carpeta donde están los PDFs. Por defecto data/raw/
 
    Returns:
        Lista de Documents con el contenido y metadata de cada página.
 
    Raises:
        FileNotFoundError: si la carpeta no existe.
        ValueError: si no hay ningún PDF en la carpeta.
    """
    if not pdf_dir.exists():
        raise FileNotFoundError(
            f"La carpeta de PDFs no existe: {pdf_dir}\n"
            "Crea la carpeta data/raw/ y coloca los PDFs ahí."
        )
 
    pdf_files = sorted(pdf_dir.glob("*.pdf"))
 
    if not pdf_files:
        raise ValueError(
            f"No se encontraron archivos PDF en: {pdf_dir}\n"
            "Asegúrate de que los PDFs estén en data/raw/"
        )
 
    documents: list[Document] = []
 
    for pdf_path in pdf_files:
        print(f"  Cargando: {pdf_path.name}")
        loader = PyPDFLoader(str(pdf_path))
        documents.extend(loader.load())
 
    print(f"\nTotal de páginas cargadas: {len(documents)}")
    print(f"Archivos procesados     : {len(pdf_files)}")
 
    return documents