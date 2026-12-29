from fastapi import HTTPException

from app.config import settings
from app.services.pdf_processor import pdf_processor
from app.services.rag_service import rag_service
from app.services.vector_store_service import vector_store_service
from app.utils.file_handler import get_file_path


class PipelineService:

    def is_document_ready(self, filename: str) -> bool:
        return vector_store_service.index_exists(filename)

    def get_index_path(self, filename: str) -> str:
        return str(vector_store_service.get_index_path(filename))

    def ingest_document(self, filename: str, force: bool = False) -> dict:
        steps = []

        already_indexed = self.is_document_ready(filename)

        if already_indexed and not force:
            return {
                "filename": filename,
                "already_indexed": True,
                "steps": steps,
                "total_chunks": None,
                "index_path": self.get_index_path(filename),
                "message": (
                    f"'{filename}' ya estaba indexado y listo para consultas. "
                    f"Usa ?force=true para re-indexar."
                ),
            }

        # ── Paso 1: Validación ────────────────────────────────────
        try:
            file_path = get_file_path(filename)
            steps.append({
                "step": "validación",
                "status": "completado",
                "detail": f"Archivo '{filename}' encontrado en disco",
            })
        except HTTPException as e:
            steps.append({
                "step": "validación",
                "status": "fallido",
                "detail": str(e.detail),
            })
            raise

        # ── Paso 2: Extracción de texto ───────────────────────────
        try:
            extraction = pdf_processor.extract_text(file_path)
            steps.append({
                "step": "extracción",
                "status": "completado",
                "detail": (
                    f"{extraction['extracted_pages']} páginas extraídas, "
                    f"{extraction['total_characters']:,} caracteres"
                ),
            })
        except HTTPException as e:
            steps.append({
                "step": "extracción",
                "status": "fallido",
                "detail": str(e.detail),
            })
            raise

        # ── Paso 3: Chunking ──────────────────────────────────────
        try:
            chunks = pdf_processor.split_text(extraction["full_text"], filename)
            steps.append({
                "step": "chunking",
                "status": "completado",
                "detail": (
                    f"{len(chunks)} chunks generados "
                    f"(tamaño: {settings.CHUNK_SIZE}, "
                    f"overlap: {settings.CHUNK_OVERLAP})"
                ),
            })
        except HTTPException as e:
            steps.append({
                "step": "chunking",
                "status": "fallido",
                "detail": str(e.detail),
            })
            raise

        # ── Paso 4: Indexación FAISS ──────────────────────────────
        try:
            result = vector_store_service.build_index(chunks, filename)
            steps.append({
                "step": "indexación",
                "status": "completado",
                "detail": (
                    f"Índice FAISS guardado en '{result['index_path']}' "
                    f"con {result['total_chunks']} vectores"
                ),
            })
        except HTTPException as e:
            steps.append({
                "step": "indexación",
                "status": "fallido",
                "detail": str(e.detail),
            })
            raise

        return {
            "filename": filename,
            "already_indexed": False,
            "steps": steps,
            "total_chunks": len(chunks),
            "index_path": result["index_path"],
            "message": (
                f"'{filename}' procesado e indexado exitosamente. "
                f"Listo para consultas con POST /rag/query"
            ),
        }

    def ask(
        self,
        question: str,
        filename: str,
        k: int | None = None,
    ) -> dict:
        if not question.strip():
            raise HTTPException(
                status_code=422,
                detail="La pregunta no puede estar vacía.",
            )

        was_indexed_now = False

        if not self.is_document_ready(filename):
            self.ingest_document(filename, force=False)
            was_indexed_now = True

        result = rag_service.query(question, filename, k)

        return {
            **result,
            "was_indexed_now": was_indexed_now,
        }


pipeline_service = PipelineService()