from pathlib import Path

from app.config import settings


def upload(client, name, content, content_type="application/pdf"):
    return client.post("/documents/upload", files={"file": (name, content, content_type)})


class TestDocumentUpload:
    def test_upload_valid_pdf(self, client, minimal_pdf_bytes):
        response = upload(client, "valid.pdf", minimal_pdf_bytes)
        assert response.status_code == 200
        assert response.json()["filename"] == "valid.pdf"

    def test_saved_file_is_identical_to_original(self, client, minimal_pdf_bytes):
        """Garantiza que el seek(0) del validador funciona: el PDF no queda corrupto."""
        upload(client, "same.pdf", minimal_pdf_bytes)
        saved = (Path(settings.UPLOAD_DIR) / "same.pdf").read_bytes()
        assert saved == minimal_pdf_bytes

    def test_rejects_fake_pdf_with_pdf_extension(self, client, fake_pdf_bytes):
        response = upload(client, "fake.pdf", fake_pdf_bytes)
        assert response.status_code == 400

    def test_rejects_wrong_extension(self, client, minimal_pdf_bytes):
        response = upload(client, "doc.txt", minimal_pdf_bytes, "text/plain")
        assert response.status_code == 400

    def test_rejects_wrong_content_type(self, client, minimal_pdf_bytes):
        response = upload(client, "doc.pdf", minimal_pdf_bytes, "text/plain")
        assert response.status_code == 400

    def test_rejects_missing_file(self, client):
        assert client.post("/documents/upload").status_code == 422

    def test_filename_is_sanitized(self, client, minimal_pdf_bytes):
        response = upload(client, "mi informe (v2).pdf", minimal_pdf_bytes)
        assert response.status_code == 200
        assert response.json()["filename"] == "mi informe (v2).pdf"
        assert (Path(settings.UPLOAD_DIR) / "mi_informe__v2_.pdf").exists()


class TestDocumentList:
    def test_empty_list(self, client):
        response = client.get("/documents/list")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_after_upload(self, client, minimal_pdf_bytes):
        upload(client, "uno.pdf", minimal_pdf_bytes)
        names = [d["filename"] for d in client.get("/documents/list").json()]
        assert names == ["uno.pdf"]


class TestExtractAndChunk:
    def test_extract_text(self, client, minimal_pdf_bytes):
        upload(client, "texto.pdf", minimal_pdf_bytes)
        data = client.get("/documents/extract/texto.pdf").json()
        assert data["total_pages"] == 1
        assert "Hola RAG" in data["preview"]

    def test_chunk_document(self, client, minimal_pdf_bytes):
        upload(client, "texto.pdf", minimal_pdf_bytes)
        data = client.get("/documents/chunk/texto.pdf").json()
        assert data["total_chunks"] >= 1

    def test_extract_nonexistent_file_returns_404(self, client):
        assert client.get("/documents/extract/no_existe.pdf").status_code == 404

    def test_path_traversal_is_blocked(self, client):
        response = client.get("/documents/extract/..%2F..%2Frequirements.txt")
        assert response.status_code == 404
