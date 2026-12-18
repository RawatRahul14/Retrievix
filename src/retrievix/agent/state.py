# === Modules ===
from typing import Annotated, TypedDict
from uuid import UUID
from langgraph.graph.message import add_messages

from retrievix.agent.schemas import ContextAnalysis, ContextSelection, ContextNode, Session


# === Agent State ===
class AgentState(TypedDict, total = False):

    # === User & Session ===
    user_id: UUID
    session_id: UUID
    active_context_id: UUID | None
    message_id: UUID

    # === Context Discovery ===
    recent_context_ids: list
    candidate_contexts: list

    # === User Query ===
    query: str
    rewritten_query: str

    # === Context Analysis ===
    active_context: ContextNode | None
    recent_messages: list
    context_analysis: ContextAnalysis | None

    # === Context Selection ===
    context_selection: ContextSelection | None

    # === Retrieval ===
    retrieved_context: str
    sources: list

    # === Memory ===
    session: Session | None
    available_contexts: list[ContextNode]

    # === Retrieval ===
    retrieved_context: str
    sources: list

    # === Evidence Evaluation ===
    is_sufficient: bool

    # === Generation ===
    answer: str
    citations: list

    # === Conversations ===
    conversation: Annotated[list, add_messages]