"""
api/main.py
───────────
Backend FastAPI del chatbot académico.

Uso:
    uvicorn api.main:app --reload

Documentación automática:
    http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from config.llm import get_llm
from rag.vectorstore import load_vectorstore
from app.classifier import ClasificadorHibrido
from app.chatbot import ChatbotAcademico
from api.schemas import ChatRequest, ChatResponse, StatsResponse, ResetResponse

# ── Rate Limiter ──────────────────────────────────────────────────────────────

limiter = Limiter(key_func=get_remote_address, default_limits=["10/minute"])

# ── Inicialización ────────────────────────────────────────────────────────────

app = FastAPI(
    title="AcadBot API",
    description="Backend del chatbot académico RAG + LLM",
    version="1.0.0",
)

# Registrar el limiter y su handler de error en la app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS — permite que el frontend haga requests al backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción limitar al dominio del frontend
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir archivos estáticos (HTML, CSS, JS)
static_path = Path(__file__).resolve().parent.parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# ── Carga del chatbot (una sola vez al arrancar) ──────────────────────────────

print("Cargando LLM...")
llm = get_llm()

print("Cargando índice FAISS...")
vectorstore = load_vectorstore()

clasificador = ClasificadorHibrido(llm=llm)
chatbot = ChatbotAcademico(
    vectorstore=vectorstore,
    llm=llm,
    clasificador=clasificador,
)

print("AcadBot API lista.")

# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    """Sirve el frontend si existe, si no muestra mensaje de bienvenida."""
    index_path = static_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"mensaje": "AcadBot API funcionando. Visita /docs para ver los endpoints."}


@app.post("/chat", response_model=ChatResponse)
@limiter.limit("10/minute")
def chat(request: Request, body: ChatRequest):
    """
    Recibe una pregunta del usuario y devuelve la respuesta del chatbot.
    Límite: 10 requests por minuto por IP.
    """
    if not body.pregunta.strip():
        raise HTTPException(status_code=400, detail="La pregunta no puede estar vacía.")

    respuesta = chatbot.chat(body.pregunta)
    return ChatResponse(respuesta=respuesta)


@app.post("/reset", response_model=ResetResponse)
@limiter.limit("10/minute")
def reset(request: Request):
    """Limpia la memoria conversacional de la sesión actual."""
    chatbot.reset()
    return ResetResponse(mensaje="Memoria reiniciada correctamente.")


@app.get("/stats", response_model=StatsResponse)
def stats():
    """Devuelve estadísticas básicas de la sesión actual."""
    return StatsResponse(
        interacciones=chatbot.num_interacciones,
        mensajes_en_memoria=chatbot.memoria.num_intercambios,
    )