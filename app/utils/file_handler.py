import shutil
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.config import settings
from app.utils.validators import sanitize_filename, validate_pdf_bytes

ALLOWED_EXTENSIONS = [".pdf"]
ALLOWED_CONTENT_TYPES = [
    "application/pdf",
    "application/octet-stream",
]


def validate_pdf(file: UploadFile) -> None:
    """Triple validación: extensión, content-type y contenido real (magic bytes)."""
    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Extensión inválida: '{file_extension}'. Solo se permiten archivos PDF.",
        )

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Content-type inválido: '{file.content_type}'. Solo se permiten archivos PDF.",
        )

    validate_pdf_bytes(file)


def save_upload_file(file: UploadFile) -> Path:
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    safe_name = sanitize_filename(file.filename)
    if not safe_name.lower().endswith(".pdf"):
        safe_name += ".pdf"

    file_path = upload_dir / safe_name

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return file_path


def get_file_size_kb(file_path: Path) -> float:
    return round(file_path.stat().st_size / 1024, 2)


def list_uploaded_files() -> list[Path]:
    upload_dir = Path(settings.UPLOAD_DIR)

    if not upload_dir.exists():
        return []

    return sorted(upload_dir.glob("*.pdf"))


def get_file_path(filename: str) -> Path:
    # Path(...).name descarta cualquier ruta ("../secreto.pdf" -> "secreto.pdf"),
    # evitando que se pueda salir de la carpeta de uploads (path traversal).
    file_path = Path(settings.UPLOAD_DIR) / Path(filename).name

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Archivo '{filename}' no encontrado en el servidor",
        )

    return file_path
