from fastapi import APIRouter, HTTPException

from app.schemas.retriever import SearchRequest, SearchResponse, RetrievedChunk
from app.services.retriever_service import retriever_service

router = APIRouter(
    prefix="/retriever",
    tags=["Retriever"],
)


@router.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest) -> SearchResponse:
    try:
        docs = retriever_service.search(
            query=request.query,
            filename=request.filename,
            k=request.k,
        )

        results = [
            RetrievedChunk(
                relevance_position=position,
                content=doc.page_content,
                source=doc.metadata.get("source", request.filename),
                chunk_index=doc.metadata.get("chunk_index", -1),
                character_count=len(doc.page_content),
            )
            for position, doc in enumerate(docs, start=1)
        ]

        return SearchResponse(
            query=request.query,
            filename=request.filename,
            total_results=len(results),
            results=results,
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado durante la búsqueda: {str(e)}",
        )