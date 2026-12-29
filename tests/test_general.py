from app import main


class TestRootEndpoint:
    def test_root_returns_200(self, client):
        assert client.get("/").status_code == 200

    def test_root_contains_app_info(self, client):
        data = client.get("/").json()
        assert data["status"] == "running"
        assert "app" in data and "version" in data


class TestHealthEndpoint:
    def test_health_ok_when_ollama_available(self, client, monkeypatch):
        monkeypatch.setattr(
            main,
            "_check_ollama",
            lambda: {"status": "ok", "llm_model_loaded": True, "embedding_model_loaded": True},
        )
        data = client.get("/health").json()
        assert data["status"] == "ok"
        assert data["ollama"]["llm_model_loaded"] is True

    def test_health_degraded_when_ollama_down(self, client, monkeypatch):
        monkeypatch.setattr(
            main,
            "_check_ollama",
            lambda: {
                "status": "unavailable",
                "error": "connection refused",
                "llm_model_loaded": False,
                "embedding_model_loaded": False,
            },
        )
        response = client.get("/health")
        assert response.status_code == 200  # la API sigue viva aunque Ollama no
        assert response.json()["status"] == "degraded"

    def test_check_ollama_handles_connection_error(self, monkeypatch):
        def boom(*args, **kwargs):
            raise ConnectionRefusedError("sin Ollama")

        monkeypatch.setattr(main.urllib.request, "urlopen", boom)
        result = main._check_ollama()
        assert result["status"] == "unavailable"
        assert result["llm_model_loaded"] is False
