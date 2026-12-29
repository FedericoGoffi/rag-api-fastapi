from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from app.config import settings
from app.schemas.pipeline import (
    AskRequest,
    AskResponse,
    AskSourceChunk,
    DocumentStatusResponse,
    IngestResponse,
    PipelineStep,
)
from app.services.pipeline_service import pipeline_service
from app.utils.file_handler import save_upload_file, validate_pdf

router = APIRouter(
    prefix="/pipeline",
    tags=["Pipeline"],
)


def _build_ask_response(result: dict) -> AskResponse:
    """Convierte el resultado del servicio en la respuesta HTTP (compartido por /ask y /upload-and-ask)."""
    sources = [
        AskSourceChunk(
            relevance_position=position,
            content=doc.page_content,
            chunk_index=doc.metadata.get("chunk_index", -1),
            character_count=len(doc.page_content),
        )
        for position, doc in enumerate(result["source_docs"], start=1)
    ]

    return AskResponse(
        question=result["question"],
        answer=result["answer"],
        filename=result["filename"],
        model=settings.LLM_MODEL,
        was_indexed_now=result["was_indexed_now"],
        total_sources=len(sources),
        sources=sources,
    )


@router.post("/ingest/{filename}", response_model=IngestResponse)
async def ingest_document(
    filename: str,
    force: bool = Query(
        default=False,
        description="Si es true, re-indexa el documento aunque ya esté indexado",
    ),
) -> IngestResponse:
    try:
        result = pipeline_service.ingest_document(filename, force=force)

        return IngestResponse(
            filename=result["filename"],
            already_indexed=result["already_indexed"],
            steps=[PipelineStep(**step) for step in result["steps"]],
            total_chunks=result["total_chunks"],
            index_path=result["index_path"],
            message=result["message"],
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado en el pipeline de ingesta: {str(e)}",
        )


@router.get("/status/{filename}", response_model=DocumentStatusResponse)
async def document_status(filename: str) -> DocumentStatusResponse:
    try:
        is_ready = pipeline_service.is_document_ready(filename)

        if is_ready:
            index_path = pipeline_service.get_index_path(filename)
            message = (
                f"'{filename}' está indexado y listo para consultas. "
                f"Usa POST /pipeline/ask para hacer preguntas."
            )
        else:
            index_path = None
            message = (
                f"'{filename}' no está indexado. "
                f"Ejecuta POST /pipeline/ingest/{filename} para procesarlo."
            )

        return DocumentStatusResponse(
            filename=filename,
            is_ready=is_ready,
            index_path=index_path,
            message=message,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al verificar el estado del documento: {str(e)}",
        )


@router.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    try:
        result = pipeline_service.ask(
            question=request.question,
            filename=request.filename,
            k=request.k,
        )

        return _build_ask_response(result)

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado en la consulta: {str(e)}",
        )


@router.post("/upload-and-ask", response_model=AskResponse)
async def upload_and_ask(
    file: UploadFile = File(..., description="Archivo PDF a consultar"),
    question: str = Form(
        ...,
        min_length=1,
        max_length=1000,
        description="Pregunta sobre el documento",
    ),
    k: int = Form(
        default=settings.TOP_K_RESULTS,
        ge=1,
        le=10,
        description="Cantidad de fragmentos a usar como contexto",
    ),
) -> AskResponse:
    try:
        validate_pdf(file)
        saved_path = save_upload_file(file)
        filename = saved_path.name

        result = pipeline_service.ask(
            question=question,
            filename=filename,
            k=k,
        )

        return _build_ask_response(result)

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado en upload-and-ask: {str(e)}",
        )