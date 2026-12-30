# === Modules ===
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# === Base Setting ===
class Settings(BaseSettings):
    """
    Configurations
    """
    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        case_sensitive = False,
        extra = "ignore"
    )

    app_name: str = "Retrievix"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    docling_artifacts_path: Path = Path("./models/docling")
    document_storage_path: Path = Path("./data/documents")

    openai_api_key: str = Field(default = "", repr = False)
    openai_model: str = "gpt-4o-mini"

    postgres_url: str = Field(default = "", repr = False)
    mongodb_url: str = Field(default = "", repr = False)
    mongodb_database: str = "retrievix"

@lru_cache
def get_settings():
    return Settings()