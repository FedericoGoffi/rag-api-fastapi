from fastapi import APIRouter

from app.schemas.persistence import (
    DeleteAllIndexesResponse,
    DeleteIndexResponse,
    IndexedDocumentInfo,
    SystemStatsResponse,
)
from app.services.persistence_service import persistence_service

router = APIRouter(
    prefix="/persistence",
    tags=["Persistence"],
)


@router.get("/stats", response_model=SystemStatsResponse)
async def system_stats() -> SystemStatsResponse:
    return SystemStatsResponse(**persistence_service.get_system_stats())


@router.get("/indexed-documents", response_model=list[IndexedDocumentInfo])
async def indexed_documents() -> list[IndexedDocumentInfo]:
    return [IndexedDocumentInfo(**d) for d in persistence_service.list_indexed_documents()]


@router.delete("/index/{filename}", response_model=DeleteIndexResponse)
async def delete_index(filename: str) -> DeleteIndexResponse:
    return DeleteIndexResponse(**persistence_service.delete_index(filename))


@router.delete("/indexes", response_model=DeleteAllIndexesResponse)
async def delete_all_indexes() -> DeleteAllIndexesResponse:
    return DeleteAllIndexesResponse(**persistence_service.delete_all_indexes())
