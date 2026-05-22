from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "city_reports"
    ollama_url: str = "http://localhost:11434"
    llm_model: str = "granite4.1:3b"
    embedding_model: str = "bge-m3"
    embedding_dim: int = 1024
    retrieval_k: int = 4
    base_data_dir: str = "../base-data"


settings = Settings()
