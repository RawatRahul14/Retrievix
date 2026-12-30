# === Modules ===
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, Field
from datetime import datetime, timezone


# === User Memory ===
class UserMemory(BaseModel):
    user_id: UUID
    nickname: str | None = None
    created_at: datetime | None = None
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

# === Context Operations ===
class ContextOperation(str, Enum):
    UPDATE = "update"
    SWITCH = "switch"
    BRANCH = "branch"
    CREATE = "create"

# === Context Selection ===
class ContextSelection(BaseModel):
    operation: ContextOperation
    selected_context_id: UUID | None = None
    confidence: float = Field(ge = 0.0, le = 1.0)
    reasoning: str

# === Summary Schema ===
class ContextSummary(BaseModel):
    topic: str = Field(description="A concise name for the conversation topic.")
    summary: str = Field(description="A concise summary of the context so far.")

# === Query Contextualization ===
class QueryRewrite(BaseModel):
    rewritten_query: str

# === Evidence Evaluation ===
class EvidenceEvaluation(BaseModel):
    is_sufficient: bool
    reasoning: str

# === Answer Generation ===
class GeneratedAnswer(BaseModel):
    answer: str
    cited_chunk_ids: list[int]
