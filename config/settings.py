from pathlib import Path
from dotenv import load_dotenv
import os
 
load_dotenv()
 
# ── Rutas base ────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent   # raíz del proyecto
DATA_DIR = BASE_DIR / "data"
 
PDF_DIR         = DATA_DIR / "raw"                  # PDFs de los cursos
VECTORSTORE_DIR = DATA_DIR / "vectorstore"          # índice FAISS persistido
 
# ── API Keys ──────────────────────────────────────────────────────────────────
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
 
# ── LLM (Gemini) ──────────────────────────────────────────────────────────────
LLM_MODEL       = "gemini-2.5-flash"   # gemini-2.5-flash-lite | gemini-2.5-flash
LLM_TEMPERATURE = 0.4
LLM_MAX_TOKENS  = 600
 
# ── Embeddings ────────────────────────────────────────────────────────────────
EMBEDDING_MODEL = "intfloat/multilingual-e5-base"
 
# ── Chunking ──────────────────────────────────────────────────────────────────
CHUNK_SIZE    = 700
CHUNK_OVERLAP = 150
 
# ── RAG ───────────────────────────────────────────────────────────────────────
RETRIEVER_K       = 4      # documentos recuperados por búsqueda
RELEVANCE_THRESHOLD = 0.2  # score mínimo para considerar un chunk relevante
 
# ── Memoria conversacional ────────────────────────────────────────────────────
MAX_HISTORY_MESSAGES = 10  # intercambios a conservar (1 intercambio = user + assistant)