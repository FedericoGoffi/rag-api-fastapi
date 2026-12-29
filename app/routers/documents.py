from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import settings
from app.schemas.document import (
    ChunkInfo,
    DocumentInfo,
    DocumentUploadResponse,
    EmbeddingInfo,
    EmbeddingsResponse,
    IndexingResponse,
    PageContent,
    TextChunkingResponse,
    TextExtractionResponse,
)
from app.services.embeddings_service import embeddings_service
from app.services.pdf_processor import pdf_processor
from app.services.vector_store_service import vector_store_service
from app.utils.file_handler import (
    get_file_path,
    get_file_size_kb,
    list_uploaded_files,
    save_upload_file,
    validate_pdf,
)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="Archivo PDF a procesar"),
) -> DocumentUploadResponse:
    try:
        validate_pdf(file)
        file_path = save_upload_file(file)
        file_size_kb = get_file_size_kb(file_path)

        return DocumentUploadResponse(
            filename=file.filename,
            file_path=str(file_path),
            file_size_kb=file_size_kb,
            message=f"Archivo '{file.filename}' subido exitosamente",
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado al guardar el archivo: {str(e)}",
        )


@router.get("/list", response_model=list[DocumentInfo])
async def list_documents() -> list[DocumentInfo]:
    try:
        files = list_uploaded_files()

        return [
            DocumentInfo(
                filename=f.name,
                file_path=str(f),
                file_size_kb=get_file_size_kb(f),
            )
            for f in files
        ]

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al listar los documentos: {str(e)}",
        )


@router.get("/extract/{filename}", response_model=TextExtractionResponse)
async def extract_text(filename: str) -> TextExtractionResponse:
    try:
        file_path = get_file_path(filename)
        result = pdf_processor.extract_text(file_path)

        return TextExtractionResponse(
            filename=filename,
            total_pages=result["total_pages"],
            extracted_pages=result["extracted_pages"],
            total_characters=result["total_characters"],
            preview=result["preview"],
            pages=[
                PageContent(
                    page_number=p["page_number"],
                    content=p["content"],
                    character_count=p["character_count"],
                )
                for p in result["pages"]
            ],
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al extraer texto del archivo '{filename}': {str(e)}",
        )


@router.get("/chunk/{filename}", response_model=TextChunkingResponse)
async def chunk_document(filename: str) -> TextChunkingResponse:
    try:
        file_path = get_file_path(filename)
        extraction = pdf_processor.extract_text(file_path)
        chunks = pdf_processor.split_text(extraction["full_text"], filename)

        return TextChunkingResponse(
            filename=filename,
            total_chunks=len(chunks),
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            chunks=[
                ChunkInfo(
                    chunk_index=chunk.metadata["chunk_index"],
                    content=chunk.page_content,
                    character_count=len(chunk.page_content),
                )
                for chunk in chunks
            ],
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al dividir el archivo '{filename}' en chunks: {str(e)}",
        )


@router.get("/embed/{filename}", response_model=EmbeddingsResponse)
async def embed_document(filename: str) -> EmbeddingsResponse:
    try:
        file_path = get_file_path(filename)
        extraction = pdf_processor.extract_text(file_path)
        chunks = pdf_processor.split_text(extraction["full_text"], filename)
        embeddings_result = embeddings_service.generate_embeddings(chunks)
        dimensions = embeddings_result[0]["embedding_dimensions"]

        return EmbeddingsResponse(
            filename=filename,
            total_chunks=len(embeddings_result),
            embedding_model=settings.EMBEDDING_MODEL,
            embedding_dimensions=dimensions,
            embeddings=[
                EmbeddingInfo(
                    chunk_index=e["chunk_index"],
                    content_preview=e["content_preview"],
                    embedding_dimensions=e["embedding_dimensions"],
                    embedding_preview=e["embedding"][:5],
                )
                for e in embeddings_result
            ],
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al generar embeddings para '{filename}': {str(e)}",
        )


@router.post("/index/{filename}", response_model=IndexingResponse)
async def index_document(filename: str) -> IndexingResponse:
    try:
        file_path = get_file_path(filename)
        extraction = pdf_processor.extract_text(file_path)
        chunks = pdf_processor.split_text(extraction["full_text"], filename)
        result = vector_store_service.build_index(chunks, filename)

        return IndexingResponse(
            filename=filename,
            total_chunks=result["total_chunks"],
            index_path=result["index_path"],
            embedding_model=settings.EMBEDDING_MODEL,
            message=f"Documento '{filename}' indexado exitosamente. "
                    f"Listo para consultas.",
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al indexar el documento '{filename}': {str(e)}",
        )