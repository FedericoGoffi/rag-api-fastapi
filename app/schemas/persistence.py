from pydantic import BaseModel, Field


class IndexedDocumentInfo(BaseModel):
    filename: str = Field(description="Nombre del documento indexado (sin extensión)")
    index_path: str = Field(description="Ruta de la carpeta del índice FAISS")
    index_size_kb: float = Field(description="Tamaño del índice en disco (KB)")


class SystemStatsResponse(BaseModel):
    total_uploaded_files: int = Field(description="PDFs subidos al servidor")
    total_indexed_documents: int = Field(description="Documentos con índice FAISS válido")
    uploads_size_kb: float = Field(description="Espacio ocupado por los PDFs (KB)")
    vector_store_size_kb: float = Field(description="Espacio ocupado por los índices (KB)")
    indexed_documents: list[IndexedDocumentInfo] = Field(
        description="Detalle de cada documento indexado"
    )


class DeleteIndexResponse(BaseModel):
    filename: str = Field(description="Documento cuyo índice se eliminó")
    deleted: bool = Field(description="True si el índice existía y fue eliminado")
    message: str = Field(description="Mensaje de resultado")


class DeleteAllIndexesResponse(BaseModel):
    deleted_count: int = Field(description="Cantidad de índices eliminados")
    message: str = Field(description="Mensaje de resultado")
