from pathlib import Path

from app.config import settings


def create_fake_index(name: str) -> Path:
    """Crea un índice 'falso' (solo los dos archivos) para probar persistencia sin Ollama."""
    folder = Path(settings.VECTOR_STORE_DIR) / name
    folder.mkdir(parents=True)
    (folder / "index.faiss").write_bytes(b"x" * 2048)
    (folder / "index.pkl").write_bytes(b"y" * 1024)
    return folder


class TestPipelineStatus:
    def test_not_indexed(self, client):
        data = client.get("/pipeline/status/nada.pdf").json()
        assert data["is_ready"] is False
        assert data["index_path"] is None

    def test_indexed(self, client):
        create_fake_index("listo")
        data = client.get("/pipeline/status/listo.pdf").json()
        assert data["is_ready"] is True
        assert data["index_path"] is not None


class TestPipelineAskValidation:
    def test_empty_question(self, client):
        response = client.post("/pipeline/ask", json={"question": "", "filename": "a.pdf"})
        assert response.status_code == 422

    def test_question_too_long(self, client):
        response = client.post("/pipeline/ask", json={"question": "a" * 1001, "filename": "a.pdf"})
        assert response.status_code == 422

    def test_missing_filename(self, client):
        assert client.post("/pipeline/ask", json={"question": "hola"}).status_code == 422

    def test_k_out_of_range(self, client):
        for k in (0, 11):
            response = client.post(
                "/pipeline/ask", json={"question": "hola", "filename": "a.pdf", "k": k}
            )
            assert response.status_code == 422

    def test_nonexistent_document_returns_404(self, client):
        response = client.post(
            "/pipeline/ask", json={"question": "hola", "filename": "no_existe.pdf"}
        )
        assert response.status_code == 404

    def test_upload_and_ask_rejects_fake_pdf(self, client, fake_pdf_bytes):
        response = client.post(
            "/pipeline/upload-and-ask",
            files={"file": ("fake.pdf", fake_pdf_bytes, "application/pdf")},
            data={"question": "hola"},
        )
        assert response.status_code == 400

    def test_ingest_nonexistent_document_returns_404(self, client):
        assert client.post("/pipeline/ingest/no_existe.pdf").status_code == 404


class TestPersistenceEndpoints:
    def test_stats_when_empty(self, client):
        data = client.get("/persistence/stats").json()
        assert data["total_uploaded_files"] == 0
        assert data["total_indexed_documents"] == 0

    def test_stats_with_upload_and_index(self, client, minimal_pdf_bytes):
        client.post(
            "/documents/upload", files={"file": ("a.pdf", minimal_pdf_bytes, "application/pdf")}
        )
        create_fake_index("a")
        data = client.get("/persistence/stats").json()
        assert data["total_uploaded_files"] == 1
        assert data["total_indexed_documents"] == 1
        assert data["vector_store_size_kb"] == 3.0

    def test_incomplete_index_is_not_listed(self, client):
        folder = create_fake_index("roto")
        (folder / "index.pkl").unlink()
        assert client.get("/persistence/indexed-documents").json() == []

    def test_delete_index(self, client):
        create_fake_index("borrar")
        response = client.delete("/persistence/index/borrar.pdf")
        assert response.status_code == 200
        assert client.get("/persistence/indexed-documents").json() == []

    def test_delete_nonexistent_index_returns_404(self, client):
        assert client.delete("/persistence/index/nada.pdf").status_code == 404

    def test_delete_all_indexes(self, client):
        create_fake_index("uno")
        create_fake_index("dos")
        data = client.delete("/persistence/indexes").json()
        assert data["deleted_count"] == 2
        assert client.get("/persistence/indexed-documents").json() == []
