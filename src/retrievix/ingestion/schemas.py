# === Modules ===
from pydantic import BaseModel, Field, field_validator


# === Chunk Record Schema ===
class ChunkRecord(BaseModel):
    chunk_index: int = Field(ge=0)
    text: str
    embedding: list[float]
    page_numbers: list[int]
    source: str

    # === Text Validation ===
    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Chunk text cannot be empty.")
        return value

    # === Embedding Validation ===
    @field_validator("embedding")
    @classmethod
    def validate_embedding(cls, value: list[float]) -> list[float]:
        if len(value) != 384:
            raise ValueError("Embedding must contain 384 dimensions.")
        return value

    # === Page Number Validation ===
    @field_validator("page_numbers")
    @classmethod
    def validate_page_numbers(cls, value: list[int]) -> list[int]:
        if any(page < 1 for page in value):
            raise ValueError("Page numbers must be positive.")
        return value