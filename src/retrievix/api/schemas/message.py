# === Modules ===
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


# === Message Response ===
class MessageResponse(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: str
    created_at: datetime | None = None
    sources: list = []
    citations: list = []
    active_context: dict | None = None

# === Session Messages Response ===
class SessionMessagesResponse(BaseModel):
    messages: list[MessageResponse]

# === Message Create Request ===
class MessageCreateRequest(BaseModel):
    content: str
    query: str

# === Message Send Response ===
class MessageSendResponse(BaseModel):
    assistant_message: MessageResponse