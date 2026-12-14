# === Modules ===
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, Field


# === Context Operation ===
class ContextOperation(str, Enum):
    REUSE = "reuse"
    UPDATE = "update"
    BRANCH = "branch"
    SWITCH = "switch"

# === User Memory ===
class UserMemory(BaseModel):
    user_id: UUID
    metadata: dict = Field(default_factory = dict)

# === Session ===
class Session(BaseModel):
    session_id: UUID
    user_id: UUID

    active_context_id: UUID | None = None
    context_ids: list[UUID] = Field(default_factory = list)

    metadata: dict = Field(default_factory = dict)

# === Context Node ===
class ContextNode(BaseModel):
    context_id: UUID
    session_id: UUID
    user_id: UUID

    topic: str
    summary: str = ""

    parent_id: UUID | None = None
    children: list[UUID] = Field(default_factory = list)

    message_ids: list[UUID] = Field(default_factory = list)
    metadata: dict = Field(default_factory = dict)

# === Context Manager Decision ===
class ContextAnalysis(BaseModel):
    is_continuation: bool
    is_active_context_sufficient: bool
    confidence: float = Field(ge = 0.0, le = 1.0)