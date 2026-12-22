# === Modules ===
from uuid import UUID

from pydantic import BaseModel, Field


# === Session Request ===
class SessionCreateRequest(BaseModel):
    title: str | None = None


# === Session Response ===
class SessionResponse(BaseModel):
    session_id: UUID
    user_id: UUID
    title: str | None = None
    active_context_id: UUID | None = None
    context_ids: list[UUID] = Field(default_factory = list)
    metadata: dict = Field(default_factory = dict)