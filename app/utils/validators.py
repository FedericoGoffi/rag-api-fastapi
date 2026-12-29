import re

from fastapi import HTTPException, UploadFile

PDF_MAGIC_BYTES = b"%PDF-"
PDF_MAGIC_LENGTH = len(PDF_MAGIC_BYTES)


def validate_pdf_bytes(file: UploadFile) -> None:
    """Verifica que el contenido real del archivo sea un PDF (magic bytes).

    La extensión y el content-type los controla quien sube el archivo, así que
    no son confiables. Los primeros bytes del contenido sí lo son.
    """
    header = file.file.read(PDF_MAGIC_LENGTH)

    # CRÍTICO: devolver el cursor al inicio. Si no, el archivo guardado
    # después perdería sus primeros bytes y quedaría corrupto.
    file.file.seek(0)

    if header != PDF_MAGIC_BYTES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"El archivo '{file.filename}' no es un PDF válido: "
                f"su contenido no corresponde al formato PDF."
            ),
        )


def sanitize_filename(filename: str) -> str:
    """Devuelve un nombre de archivo seguro para guardar en disco.

    - Se queda solo con el nombre (descarta rutas como ../../etc/passwd).
    - Reemplaza todo carácter que no sea letra, número, '-', '_' o '.' por '_'.
    - Si no queda nada útil, usa 'documento'.
    """
    name = (filename or "").replace("\\", "/").split("/")[-1]
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", name)
    name = name.strip("._")

    # Conservar la extensión aunque el strip anterior la haya afectado
    return name or "documento"
