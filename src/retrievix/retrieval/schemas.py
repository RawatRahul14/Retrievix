# === Modules ===
from pydantic import BaseModel


# === Retriever Model ===
class RetrievalResult(BaseModel):
    id: int
    document_id: int
    filename: str
    chunk_index: int
    text: str
    page_numbers: list[int]
    similarity: float
    reranker_score: float | None = None

# === Retrieved Schema Model ====
class RetrievedContext(BaseModel):
    query: str
    sources: list[RetrievalResult]
    context_text: str