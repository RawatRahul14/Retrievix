# === Modules ===
from uuid import UUID

from pydantic import BaseModel, Field


# === Session Request ===
class SessionCreateRequest(BaseModel):
    user_id: UUID
    metadata: dict = Field(default_factory = dict)

# === Session Response ===
class SessionResponse(BaseModel):
    session_id: UUID
    user_id: UUID
    active_context_id: UUID | None = None
    context_ids: list[UUID] = Field(default_factory = list)
    metadata: dict = Field(default_factory = dict)