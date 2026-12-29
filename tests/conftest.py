import io

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app


def build_pdf_bytes(text: str = "Hola RAG") -> bytes:
    """Genera un PDF mínimo pero válido (con tabla xref correcta) que contiene `text`."""
    stream = f"BT /F1 24 Tf 72 700 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"<</Type /Catalog /Pages 2 0 R>>",
        b"<</Type /Pages /Kids [3 0 R] /Count 1>>",
        b"<</Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources <</Font <</F1 5 0 R>>>>>>",
        b"<</Length " + str(len(stream)).encode() + b">>\nstream\n" + stream + b"\nendstream",
        b"<</Type /Font /Subtype /Type1 /BaseFont /Helvetica>>",
    ]

    pdf = b"%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"

    xref_position = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n".encode()
    pdf += b"0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n".encode()
    pdf += (
        f"trailer\n<</Size {len(objects) + 1} /Root 1 0 R>>\n"
        f"startxref\n{xref_position}\n%%EOF\n"
    ).encode()
    return pdf


MINIMAL_PDF_BYTES = build_pdf_bytes()
FAKE_PDF_BYTES = b"Esto no es un PDF, es un archivo de texto disfrazado"


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    """Cada test usa carpetas temporales: nunca toca tus uploads/ ni vector_store/ reales."""
    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setattr(settings, "VECTOR_STORE_DIR", str(tmp_path / "vector_store"))


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def minimal_pdf_bytes() -> bytes:
    return MINIMAL_PDF_BYTES


@pytest.fixture
def fake_pdf_bytes() -> bytes:
    return FAKE_PDF_BYTES


@pytest.fixture
def minimal_pdf_file(minimal_pdf_bytes):
    return ("test_minimal.pdf", io.BytesIO(minimal_pdf_bytes), "application/pdf")


@pytest.fixture
def fake_pdf_file(fake_pdf_bytes):
    return ("fake.pdf", io.BytesIO(fake_pdf_bytes), "application/pdf")
