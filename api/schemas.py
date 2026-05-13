from pydantic import BaseModel


class ChatRequest(BaseModel):
    pregunta: str


class ChatResponse(BaseModel):
    respuesta: str


class StatsResponse(BaseModel):
    interacciones: int
    mensajes_en_memoria: int


class ResetResponse(BaseModel):
    mensaje: str