from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str
    gemini_embedding_model: str = "gemini-embedding-001"
    embed_ingest_batch_size: int = 8
    embed_ingest_delay_seconds: float = 2.0
    embed_ingest_retry_seconds: int = 40
    database_url: str
    chroma_persist_directory: str = "knowledge/chroma"
    checkpoint_db_path: str = "checkpoints.db"
    log_level: str = "INFO"
    sop_documents_path: str = "knowledge/hospital_docs"

    # AWS S3 Configuration
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"
    s3_bucket_name: str = "clinical-sop-documents"

    # Gmail API Configuration
    google_client_id: str = ""
    google_client_secret: str = ""
    gmail_refresh_token: str = ""


settings = Settings()
