from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Local-Folder-RAG"
    sqlite_path: str = "./data/app.db"

    embedding_base_url: str = "http://127.0.0.1:8001"

    milvus_host: str = "127.0.0.1"
    milvus_port: int = 19530
    milvus_collection: str = "rag_chunks"
    milvus_metric_type: str = "IP"

    api_secret: str = "dev-secret-change-me"


settings = Settings()

