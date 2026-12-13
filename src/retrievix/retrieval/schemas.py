# === Modules ===
from pydantic import BaseModel, Field


# === Retriever Model ===
class RetrievalResult(BaseModel):
    id: int = Field()
    document_id: int
    filename: str
    chunk_index: int
    text: str
    page_numbers: list[int]
    similarity: float