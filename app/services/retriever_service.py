from fastapi import HTTPException
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever

from app.config import settings
from app.services.vector_store_service import vector_store_service


class RetrieverService:

    def get_retriever(
        self,
        filename: str,
        k: int | None = None,
    ) -> VectorStoreRetriever:
        if k is None:
            k = settings.TOP_K_RESULTS

        vector_store = vector_store_service.load_index(filename)

        return vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k},
        )

    def search(
        self,
        query: str,
        filename: str,
        k: int | None = None,
    ) -> list[Document]:
        if not query.strip():
            raise HTTPException(
                status_code=422,
                detail="La consulta no puede estar vacía.",
            )

        try:
            retriever = self.get_retriever(filename, k)
            return retriever.invoke(query)

        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al buscar en el índice de '{filename}': {str(e)}",
            )


retriever_service = RetrieverService()