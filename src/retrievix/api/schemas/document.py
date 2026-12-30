# === Modules ===
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


# === Document Response ===
class DocumentResponse(BaseModel):
    """
    Defines the response structure for a document.
    """
    document_id: int
    user_id: UUID
    filename: str
    file_type: str
    chunk_count: int
    created_at: datetime
    status: Literal["ready"] = "ready"

# === Documents Response ===
class DocumentsResponse(BaseModel):
    """
    Defines the response structure for a collection of documents.
    """
    documents: list[DocumentResponse]

# === Document Upload Response ===
class DocumentUploadResponse(BaseModel):
    """
    Defines the response structure for a document upload operation.
    """
    document: DocumentResponse