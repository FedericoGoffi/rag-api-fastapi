# RAG API

API de **Retrieval Augmented Generation** 100% local y gratuita: subís un PDF, se indexa y le hacés preguntas en lenguaje natural. Construida con FastAPI, LangChain, FAISS y Ollama.

```
PDF → extraer texto → chunks → embeddings → índice FAISS → búsqueda semántica → LLM → respuesta + fuentes
```

## Stack

| Componente | Tecnología |
|---|---|
| API | FastAPI + Pydantic |
| Orquestación | LangChain (LCEL) |
| LLM | Ollama · `qwen2.5:3b` |
| Embeddings | Ollama · `nomic-embed-text` |
| Vector store | FAISS (persistido en disco) |
| PDF | pypdf |
| Tests | pytest + httpx (no requieren Ollama) |

## Requisitos

- Python **3.11** (con 3.13 `faiss-cpu`/`numpy` pueden fallar al instalar)
- [Ollama](https://ollama.com) corriendo en `localhost:11434`

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

## Instalación

```bash
py -3.11 -m venv venv
venv\Scripts\activate          # Windows (CMD)
pip install -r requirements.txt
copy .env.example .env         # opcional
uvicorn app.main:app --reload
```

Documentación interactiva: http://localhost:8000/docs

## Uso rápido

```bash
# Subir y preguntar en un solo paso (indexa automáticamente la primera vez)
curl -X POST http://localhost:8000/pipeline/upload-and-ask \
  -F "file=@documento.pdf" -F "question=¿De qué trata el documento?"
```

## Endpoints

| Grupo | Método y ruta | Descripción |
|---|---|---|
| General | `GET /`, `GET /health` | Estado de la API y de Ollama (modelos cargados) |
| Documents | `POST /documents/upload` | Sube un PDF (valida extensión, content-type y magic bytes) |
| | `GET /documents/list` | Lista los PDFs subidos |
| | `GET /documents/extract/{f}` · `/chunk/{f}` · `/embed/{f}` | Pasos intermedios, útiles para depurar |
| | `POST /documents/index/{f}` | Construye el índice FAISS |
| Retriever | `POST /retriever/search` | Búsqueda semántica sin LLM |
| RAG | `POST /rag/query` | Pregunta sobre un documento ya indexado |
| Pipeline | `POST /pipeline/ingest/{f}?force=` | Ingesta completa e idempotente |
| | `GET /pipeline/status/{f}` | ¿Está indexado? |
| | `POST /pipeline/ask` | Pregunta (indexa solo si hace falta) |
| | `POST /pipeline/upload-and-ask` | Subir + preguntar en un paso |
| Persistence | `GET /persistence/stats` · `/indexed-documents` | Estadísticas y documentos indexados |
| | `DELETE /persistence/index/{f}` · `/indexes` | Borra índices (conserva los PDFs) |
| LLM | `POST /llm/chat` | Chat directo con el modelo |

## Estructura

```
app/
├── main.py            # App FastAPI, CORS, routers, health check
├── config.py          # Settings centralizados (pydantic-settings, .env)
├── routers/           # Capa HTTP: validan entrada y traducen a respuestas
├── schemas/           # Modelos Pydantic de request/response
├── services/          # Lógica de negocio (PDF, embeddings, FAISS, RAG, pipeline)
└── utils/             # Manejo de archivos y validadores
tests/                 # 41 tests, sin dependencia de Ollama
```

Flujo de capas: `routers → services → utils`. Los servicios son singletons de módulo.

## Tests

```bash
pytest
```

Cada test usa carpetas temporales, así que nunca tocan tus `uploads/` ni `vector_store/`.

## Configuración (`.env`)

Ver `.env.example`. Los parámetros más relevantes: `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K_RESULTS`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS`.
