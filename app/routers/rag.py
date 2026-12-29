from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas.rag import RAGQueryRequest, RAGQueryResponse, RAGSourceChunk
from app.services.rag_service import rag_service

router = APIRouter(
    prefix="/rag",
    tags=["RAG"],
)


@router.post("/query", response_model=RAGQueryResponse)
async def rag_query(request: RAGQueryRequest) -> RAGQueryResponse:
    try:
        result = rag_service.query(
            question=request.question,
            filename=request.filename,
            k=request.k,
        )

        sources = [
            RAGSourceChunk(
                relevance_position=position,
                content=doc.page_content,
                chunk_index=doc.metadata.get("chunk_index", -1),
                character_count=len(doc.page_content),
            )
            for position, doc in enumerate(result["source_docs"], start=1)
        ]

        return RAGQueryResponse(
            question=result["question"],
            answer=result["answer"],
            filename=result["filename"],
            model=settings.LLM_MODEL,
            total_sources=len(sources),
            sources=sources,
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado en la consulta RAG: {str(e)}",
        )