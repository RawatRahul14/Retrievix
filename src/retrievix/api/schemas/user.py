# === Modules ===
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


# === User Request ===
class UserCreateRequest(BaseModel):
    nickname: str = Field(min_length = 1, max_length = 64)

    @field_validator("nickname", mode = "before")
    @classmethod
    def trim_nickname(cls, value):
        return value.strip() if isinstance(value, str) else value

# === User Response ===
class UserResponse(BaseModel):
    user_id: UUID
    nickname: str | None = None
    created_at: datetime | None = None
    session_count: int | None = None