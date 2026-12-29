from pydantic import BaseModel, Field

from app.config import settings


class SearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Pregunta o consulta en lenguaje natural",
    )
    filename: str = Field(
        ...,
        min_length=1,
        description="Nombre del archivo PDF donde buscar (debe estar indexado)",
    )
    k: int = Field(
        default=settings.TOP_K_RESULTS,
        ge=1,
        le=10,
        description="Cantidad de chunks a recuperar (entre 1 y 10)",
    )


class RetrievedChunk(BaseModel):
    relevance_position: int = Field(
        description="Posición de relevancia (1 = más relevante)"
    )
    content: str = Field(
        description="Texto del chunk recuperado"
    )
    source: str = Field(
        description="Nombre del documento de origen"
    )
    chunk_index: int = Field(
        description="Índice del chunk en el documento original"
    )
    character_count: int = Field(
        description="Cantidad de caracteres del chunk"
    )


class SearchResponse(BaseModel):
    query: str = Field(description="Consulta original del usuario")
    filename: str = Field(description="Documento donde se realizó la búsqueda")
    total_results: int = Field(description="Cantidad de chunks recuperados")
    results: list[RetrievedChunk] = Field(
        description="Chunks recuperados ordenados por relevancia"
    )