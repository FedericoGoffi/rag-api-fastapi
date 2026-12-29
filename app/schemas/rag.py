from pydantic import BaseModel, Field

from app.config import settings


class RAGQueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Pregunta en lenguaje natural sobre el documento",
    )
    filename: str = Field(
        ...,
        min_length=1,
        description="Nombre del archivo PDF a consultar (debe estar indexado)",
    )
    k: int = Field(
        default=settings.TOP_K_RESULTS,
        ge=1,
        le=10,
        description="Cantidad de chunks a usar como contexto (entre 1 y 10)",
    )


class RAGSourceChunk(BaseModel):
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


class RAGQueryResponse(BaseModel):
    question: str = Field(
        description="Pregunta original del usuario"
    )
    answer: str = Field(
        description="Respuesta generada basada en el documento"
    )
    filename: str = Field(
        description="Documento consultado"
    )
    model: str = Field(
        description="Modelo de lenguaje utilizado"
    )
    total_sources: int = Field(
        description="Cantidad de fragmentos usados como contexto"
    )
    sources: list[RAGSourceChunk] = Field(
        description="Fragmentos del documento usados para generar la respuesta"
    )