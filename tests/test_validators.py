import io

import pytest
from fastapi import HTTPException, UploadFile

from app.utils.validators import PDF_MAGIC_BYTES, sanitize_filename, validate_pdf_bytes


def make_upload(content: bytes, filename: str = "x.pdf") -> UploadFile:
    return UploadFile(file=io.BytesIO(content), filename=filename)


class TestSanitizeFilename:
    def test_keeps_safe_name(self):
        assert sanitize_filename("informe-2026_v1.pdf") == "informe-2026_v1.pdf"

    def test_replaces_spaces_and_special_chars(self):
        assert sanitize_filename("mi informe (final)!.pdf") == "mi_informe__final__.pdf"

    def test_blocks_path_traversal(self):
        assert sanitize_filename("../../etc/passwd") == "passwd"
        assert sanitize_filename("..\\..\\windows\\system32\\x.pdf") == "x.pdf"

    def test_fallback_when_nothing_left(self):
        assert sanitize_filename("") == "documento"
        assert sanitize_filename("...") == "documento"


class TestValidatePdfBytes:
    def test_accepts_real_pdf(self, minimal_pdf_bytes):
        validate_pdf_bytes(make_upload(minimal_pdf_bytes))  # no lanza excepción

    def test_rejects_fake_pdf(self, fake_pdf_bytes):
        with pytest.raises(HTTPException) as exc:
            validate_pdf_bytes(make_upload(fake_pdf_bytes))
        assert exc.value.status_code == 400

    def test_rejects_empty_file(self):
        with pytest.raises(HTTPException):
            validate_pdf_bytes(make_upload(b""))

    def test_cursor_is_reset_after_validation(self, minimal_pdf_bytes):
        """Si falta el seek(0), el archivo guardado perdería los primeros 5 bytes."""
        upload = make_upload(minimal_pdf_bytes)
        validate_pdf_bytes(upload)
        assert upload.file.tell() == 0
        assert upload.file.read().startswith(PDF_MAGIC_BYTES)
