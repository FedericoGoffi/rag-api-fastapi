import shutil
from pathlib import Path

from fastapi import HTTPException

from app.config import settings
from app.services.vector_store_service import vector_store_service
from app.utils.file_handler import get_file_size_kb, list_uploaded_files


class PersistenceService:

    def _vector_store_dir(self) -> Path:
        return Path(settings.VECTOR_STORE_DIR)

    def _get_folder_size_kb(self, folder: Path) -> float:
        if not folder.exists():
            return 0.0

        total_bytes = sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())
        return round(total_bytes / 1024, 2)

    def list_indexed_documents(self) -> list[dict]:
        base_dir = self._vector_store_dir()

        if not base_dir.exists():
            return []

        documents = []
        for folder in sorted(p for p in base_dir.iterdir() if p.is_dir()):
            # Un índice FAISS válido necesita los DOS archivos
            if (folder / "index.faiss").exists() and (folder / "index.pkl").exists():
                documents.append({
                    "filename": folder.name,
                    "index_path": str(folder),
                    "index_size_kb": self._get_folder_size_kb(folder),
                })

        return documents

    def get_system_stats(self) -> dict:
        uploaded = list_uploaded_files()
        indexed = self.list_indexed_documents()

        return {
            "total_uploaded_files": len(uploaded),
            "total_indexed_documents": len(indexed),
            "uploads_size_kb": round(sum(get_file_size_kb(f) for f in uploaded), 2),
            "vector_store_size_kb": self._get_folder_size_kb(self._vector_store_dir()),
            "indexed_documents": indexed,
        }

    def delete_index(self, filename: str) -> dict:
        index_path = vector_store_service.get_index_path(filename)

        if not index_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"No existe un índice para '{filename}'.",
            )

        try:
            shutil.rmtree(index_path)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al eliminar el índice de '{filename}': {str(e)}",
            )

        return {
            "filename": filename,
            "deleted": True,
            "message": f"Índice de '{filename}' eliminado. El PDF original se conserva.",
        }

    def delete_all_indexes(self) -> dict:
        base_dir = self._vector_store_dir()
        count = len(self.list_indexed_documents())

        try:
            if base_dir.exists():
                shutil.rmtree(base_dir)
            base_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error al eliminar los índices: {str(e)}",
            )

        return {
            "deleted_count": count,
            "message": f"{count} índice(s) eliminado(s). Los PDFs originales se conservan.",
        }


persistence_service = PersistenceService()
