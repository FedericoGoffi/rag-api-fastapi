from pathlib import Path

from fastapi import HTTPException
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from app.config import settings


class VectorStoreService:

    def get_index_path(self, filename: str) -> Path:
        stem = Path(filename).stem
        return Path(settings.VECTOR_STORE_DIR) / stem

    def _get_embeddings_model(self) -> OllamaEmbeddings:
        return OllamaEmbeddings(
            model=settings.EMBEDDING_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
        )

    def index_exists(self, filename: str) -> bool:
        index_path = self.get_index_path(filename)
        faiss_file = index_path / "index.faiss"
        pkl_file = index_path / "index.pkl"
        return faiss_file.exists() and pkl_file.exists()

    def build_index(self, chunks: list[Document], filename: str) -> dict:
        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="No hay chunks para indexar.",
            )

        try:
            embeddings_model = self._get_embeddings_model()
            vector_store = FAISS.from_documents(chunks, embeddings_model)

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al construir el índice FAISS: {str(e)}",
            )

        try:
            index_path = self.get_index_path(filename)
            index_path.mkdir(parents=True, exist_ok=True)
            vector_store.save_local(str(index_path))

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al guardar el índice en disco: {str(e)}",
            )

        return {
            "total_chunks": len(chunks),
            "index_path": str(index_path),
        }

    def load_index(self, filename: str) -> FAISS:
        if not self.index_exists(filename):
            raise HTTPException(
                status_code=404,
                detail=f"No existe un índice para '{filename}'. "
                       f"Procesa el documento primero con POST /documents/index/{filename}",
            )

        try:
            index_path = self.get_index_path(filename)
            embeddings_model = self._get_embeddings_model()

            return FAISS.load_local(
                str(index_path),
                embeddings_model,
                allow_dangerous_deserialization=True,
            )

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al cargar el índice FAISS de '{filename}': {str(e)}",
            )

    def similarity_search(
        self,
        query: str,
        filename: str,
        k: int | None = None,
    ) -> list[Document]:
        if k is None:
            k = settings.TOP_K_RESULTS

        vector_store = self.load_index(filename)

        try:
            return vector_store.similarity_search(query, k=k)

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al buscar en el índice de '{filename}': {str(e)}",
            )


vector_store_service = VectorStoreService()