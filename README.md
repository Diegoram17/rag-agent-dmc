# AcadBot — Chatbot Académico con RAG

Asistente académico inteligente que responde preguntas sobre cursos universitarios
combinando búsqueda vectorial en documentos PDF con un LLM (Google Gemini).

## Características

- **Tres rutas de respuesta**: conversacional, RAG con contexto y fallback amigable
- **Ingesta de documentos**: carga automática de todos los PDFs en `data/raw/`
- **Búsqueda vectorial**: FAISS + embeddings multilingües de HuggingFace
- **Clasificador híbrido**: keywords para casos claros, LLM para preguntas ambiguas
- **Memoria conversacional**: historial con límite configurable para respuestas coherentes
- **Guardrails**: filtro de preguntas fuera del ámbito académico
- **Diseño modular**: cada componente en su propio módulo, fácil de extender

## Arquitectura

```
Pregunta del usuario
        │
        ▼
  Guardrail @check ──► Rechazado (fuera de ámbito)
        │
        ▼
  Clasificador híbrido
        │
   ┌────┴─────┐
   ▼          ▼
CONVERSACIONAL  RAG
   │            │
   │        Búsqueda FAISS
   │            │
   │      ┌─────┴──────┐
   │      ▼            ▼
   │  Con contexto  Sin contexto
   │  (RAG clásico) (Fallback amigable)
   │      │            │
   └──────┴────────────┘
                │
                ▼
           LLM (Gemini)
                │
                ▼
           Respuesta
```

## Tecnologías

| Componente | Tecnología |
|---|---|
| LLM | Google Gemini 2.5 Flash Lite |
| Embeddings | HuggingFace `intfloat/multilingual-e5-base` |
| Vectorstore | FAISS (persistido en disco) |
| Framework | LangChain |
| Carga de PDFs | PyPDFLoader |
| Entorno | Python 3.10+ |

## Estructura del proyecto

```
rag-chatbot-academico/
├── app/
│   ├── __init__.py
│   ├── chatbot.py          # Clase ChatbotAcademico (lógica principal)
│   ├── classifier.py       # ClasificadorHíbrido (keywords + LLM)
│   ├── guardrails.py       # Decorador @check
│   └── memory.py           # MemoriaConversacional
├── config/
│   ├── __init__.py
│   ├── llm.py              # Instancia del LLM
│   └── settings.py         # Parámetros centralizados
├── data/
│   ├── raw/                # PDFs de los cursos (agregar aquí)
│   └── vectorstore/        # Índice FAISS (generado automáticamente)
├── prompts/
│   ├── __init__.py
│   ├── conversational_prompt.py
│   ├── fallback_prompt.py
│   └── rag_prompt.py
├── rag/
│   ├── __init__.py
│   ├── chunker.py          # División de documentos en chunks
│   ├── loader.py           # Carga de PDFs
│   └── vectorstore.py      # Build, load y search FAISS
├── scripts/
│   └── build_index.py      # Construye el índice FAISS desde los PDFs
├── .env                    # API keys (no subir a Git)
├── .gitignore
├── main.py                 # Punto de entrada
├── README.md
└── requirements.txt
```

## Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/danielgc090997/rag-agent-dmc.git
cd rag-agent-dmc
```

2. Crea y activa el entorno virtual:
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

3. Instala las dependencias:
```bash
pip install -r requirements.txt
```

4. Configura las variables de entorno — crea un archivo `.env` en la raíz:
```
GOOGLE_API_KEY=tu_api_key_aquí
```

5. Coloca los PDFs de los cursos en `data/raw/`

## Uso

### Primer uso — construir el índice

Ejecuta esto una sola vez, y cada vez que agregues o cambies PDFs:

```bash
python scripts/build_index.py
```

### Iniciar el chatbot

```bash
python main.py
```

### Comandos disponibles en el chat

| Comando | Acción |
|---|---|
| `memoria` | Muestra el historial de la sesión |
| `stats` | Muestra número de interacciones |
| `reset` | Limpia la memoria de la sesión |
| `salir` | Termina el programa |

## Configuración

Todos los parámetros están centralizados en `config/settings.py`:

```python
CHUNK_SIZE            = 500    # Tamaño de cada fragmento de documento
CHUNK_OVERLAP         = 100    # Solapamiento entre fragmentos
RETRIEVER_K           = 3      # Documentos recuperados por búsqueda
RELEVANCE_THRESHOLD   = 0.7    # Umbral mínimo de relevancia FAISS
MAX_HISTORY_MESSAGES  = 10     # Intercambios máximos en memoria
LLM_MODEL             = "gemini-2.5-flash-lite"
```

## Mejoras futuras

- Interfaz web con FastAPI + React
- Evaluación automática de respuestas (métricas RAG: faithfulness, relevancy)
- Soporte para más formatos de documento (DOCX, TXT, Markdown)
- Autenticación por usuario con memoria persistente entre sesiones
- Panel de administración para subir documentos sin tocar código

## Licencia

MIT License — libre para usar y modificar.