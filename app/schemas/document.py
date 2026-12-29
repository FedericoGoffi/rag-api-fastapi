from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo subido")
    file_path: str = Field(description="Ruta donde se guardó el archivo")
    file_size_kb: float = Field(description="Tamaño del archivo en kilobytes")
    message: str = Field(description="Mensaje de confirmación")


class DocumentInfo(BaseModel):
    filename: str = Field(description="Nombre del archivo")
    file_path: str = Field(description="Ruta del archivo en el servidor")
    file_size_kb: float = Field(description="Tamaño del archivo en kilobytes")


class PageContent(BaseModel):
    page_number: int = Field(description="Número de página (comienza en 1)")
    content: str = Field(description="Texto extraído de la página")
    character_count: int = Field(description="Cantidad de caracteres en la página")


class TextExtractionResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo procesado")
    total_pages: int = Field(description="Total de páginas del PDF")
    extracted_pages: int = Field(description="Páginas con texto extraído exitosamente")
    total_characters: int = Field(description="Total de caracteres extraídos")
    preview: str = Field(description="Primeros 500 caracteres del texto extraído")
    pages: list[PageContent] = Field(description="Contenido extraído por página")


class ChunkInfo(BaseModel):
    chunk_index: int = Field(description="Posición del chunk en la secuencia (comienza en 0)")
    content: str = Field(description="Texto del chunk")
    character_count: int = Field(description="Cantidad de caracteres en el chunk")


class TextChunkingResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo procesado")
    total_chunks: int = Field(description="Cantidad total de chunks generados")
    chunk_size: int = Field(description="Tamaño máximo configurado por chunk en caracteres")
    chunk_overlap: int = Field(description="Superposición configurada entre chunks en caracteres")
    chunks: list[ChunkInfo] = Field(description="Lista de chunks generados")


class EmbeddingInfo(BaseModel):
    chunk_index: int = Field(description="Índice del chunk vectorizado")
    content_preview: str = Field(description="Primeros 100 caracteres del chunk")
    embedding_dimensions: int = Field(description="Cantidad de dimensiones del vector")
    embedding_preview: list[float] = Field(description="Primeros 5 valores del vector")


class EmbeddingsResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo procesado")
    total_chunks: int = Field(description="Cantidad de chunks vectorizados")
    embedding_model: str = Field(description="Modelo de embeddings utilizado")
    embedding_dimensions: int = Field(description="Dimensiones de cada vector generado")
    embeddings: list[EmbeddingInfo] = Field(description="Preview de los embeddings generados")


class IndexingResponse(BaseModel):
    filename: str = Field(description="Nombre del archivo indexado")
    total_chunks: int = Field(description="Cantidad de chunks almacenados en el índice")
    index_path: str = Field(description="Ruta donde se guardó el índice FAISS")
    embedding_model: str = Field(description="Modelo utilizado para generar los embeddings")
    message: str = Field(description="Mensaje de confirmación")