from fastapi import HTTPException
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from app.config import settings


class EmbeddingsService:

    def get_embeddings_model(self) -> OllamaEmbeddings:
        return OllamaEmbeddings(
            model=settings.EMBEDDING_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
        )

    def generate_embeddings(self, chunks: list[Document]) -> list[dict]:
        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="No hay chunks para vectorizar.",
            )

        try:
            model = self.get_embeddings_model()
            texts = [chunk.page_content for chunk in chunks]
            vectors = model.embed_documents(texts)

        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al generar embeddings con Ollama: {str(e)}",
            )

        result = []
        for chunk, vector in zip(chunks, vectors):
            result.append(
                {
                    "chunk_index": chunk.metadata["chunk_index"],
                    "source": chunk.metadata["source"],
                    "content": chunk.page_content,
                    "content_preview": chunk.page_content[:100],
                    "embedding": vector,
                    "embedding_dimensions": len(vector),
                }
            )

        return result

    def embed_query(self, query: str) -> list[float]:
        try:
            model = self.get_embeddings_model()
            return model.embed_query(query)

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al vectorizar la consulta: {str(e)}",
            )

embeddings_service = EmbeddingsService()