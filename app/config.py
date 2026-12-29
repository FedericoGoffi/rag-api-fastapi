from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # ---Aplication------------------------------------------
    APP_NAME: str = "RAG API"
    APP_VERSION: str = "0.1.0"
    APP_DESCRIPTION: str = "API de Retrieval Augmented Generation con FastAPI y Ollama"
    DEBUG: bool = True
    
    #---Ollama-----------------------------------------------
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "qwen2.5:3b"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 512
    
    #---Storage paths----------------------------------------
    UPLOAD_DIR: str = "uploads"
    VECTOR_STORE_DIR: str = "vector_store"
    
    #---RAG parameters---------------------------------------
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RESULTS: int = 4
    
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
