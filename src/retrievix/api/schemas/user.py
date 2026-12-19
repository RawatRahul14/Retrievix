# === Modules ===
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


# === User Request ===
class UserCreateRequest(BaseModel):
    user_id: UUID

# === User Response ===
class UserResponse(BaseModel):
    user_id: UUID
    created_at: datetime | None = None
    session_count: int | None = None