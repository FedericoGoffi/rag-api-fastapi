from typing import Literal

from pydantic import BaseModel, Field

from app.config import settings


class PipelineStep(BaseModel):
    step: str = Field(description="Nombre del paso del pipeline")
    status: Literal["completado", "fallido", "omitido"] = Field(
        description="Estado del paso"
    )
    detail: str = Field(description="Detalle del resultado del paso")


class IngestResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo procesado")
    already_indexed: bool = Field(
        description="True si el documento ya estaba indexado antes de esta llamada"
    )
    steps: list[PipelineStep] = Field(
        description="Resultado detallado de cada paso del pipeline"
    )
    total_chunks: int | None = Field(
        description="Chunks generados (None si ya estaba indexado)"
    )
    index_path: str = Field(description="Ruta del índice FAISS")
    message: str = Field(description="Mensaje de resultado del pipeline")


class DocumentStatusResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo consultado")
    is_ready: bool = Field(
        description="True si el documento está indexado y listo para consultas RAG"
    )
    index_path: str | None = Field(
        description="Ruta del índice FAISS si existe, None si no está indexado"
    )
    message: str = Field(description="Descripción del estado actual del documento")


class AskSourceChunk(BaseModel):
    relevance_position: int = Field(
        description="Posición de relevancia (1 = más relevante)"
    )
    content: str = Field(
        description="Texto del fragmento usado como contexto"
    )
    chunk_index: int = Field(
        description="Índice del fragmento en el documento original"
    )
    character_count: int = Field(
        description="Cantidad de caracteres del fragmento"
    )


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Pregunta en lenguaje natural sobre el documento",
    )
    filename: str = Field(
        ...,
        min_length=1,
        description="Nombre del PDF a consultar (debe estar subido con /documents/upload)",
    )
    k: int = Field(
        default=settings.TOP_K_RESULTS,
        ge=1,
        le=10,
        description="Cantidad de fragmentos a usar como contexto",
    )


class AskResponse(BaseModel):
    question: str = Field(description="Pregunta original del usuario")
    answer: str = Field(description="Respuesta generada basada en el documento")
    filename: str = Field(description="Documento consultado")
    model: str = Field(description="Modelo de lenguaje utilizado")
    was_indexed_now: bool = Field(
        description="True si el documento fue indexado durante esta llamada"
    )
    total_sources: int = Field(
        description="Cantidad de fragmentos usados como contexto"
    )
    sources: list[AskSourceChunk] = Field(
        description="Fragmentos del documento usados para generar la respuesta"
    )