import json
import urllib.request

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import documents as documents_router
from app.routers import llm as llm_router
from app.routers import persistence as persistence_router
from app.routers import pipeline as pipeline_router
from app.routers import rag as rag_router
from app.routers import retriever as retriever_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(llm_router.router)
app.include_router(documents_router.router)
app.include_router(retriever_router.router)
app.include_router(rag_router.router)
app.include_router(pipeline_router.router)
app.include_router(persistence_router.router)


@app.get("/", tags=["General"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }


def _check_ollama() -> dict:
    """Consulta a Ollama y verifica que los modelos necesarios estén descargados."""
    try:
        url = f"{settings.OLLAMA_BASE_URL}/api/tags"
        with urllib.request.urlopen(url, timeout=3) as response:
            data = json.loads(response.read())

        model_names = [m["name"] for m in data.get("models", [])]
        return {
            "status": "ok",
            "llm_model_loaded": any(settings.LLM_MODEL in n for n in model_names),
            "embedding_model_loaded": any(settings.EMBEDDING_MODEL in n for n in model_names),
        }

    except Exception as e:
        return {
            "status": "unavailable",
            "error": str(e),
            "llm_model_loaded": False,
            "embedding_model_loaded": False,
        }


@app.get("/health", tags=["General"])
async def health_check():
    ollama = _check_ollama()
    return {
        "status": "ok" if ollama["status"] == "ok" else "degraded",
        "llm_model": settings.LLM_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
        "ollama_url": settings.OLLAMA_BASE_URL,
        "ollama": ollama,
    }
