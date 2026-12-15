# === Modules ===
from retrievix.agent.memory.context_discovery import discover_candidate_contexts
from retrievix.agent.state import AgentState


# === Context Discovery Node ===
async def context_discovery_node(
    state: AgentState
) -> AgentState:
    """
    Discovers potentially relevant conversation contexts when the active context is insufficient.

    Uses recent context IDs and keyword matching to generate a shortlist of candidate contexts.
    """
    ## === Discover Candidate Contexts ===
    if not state.get("context_analysis"):
        raise ValueError("Context analysis is required.")

    if state["context_analysis"].is_active_context_sufficient:
        return state

    candidates = discover_candidate_contexts(
        query = state["query"],
        contexts = state["available_contexts"],
        active_context_id = state.get("active_context_id"),
        recent_context_ids = state["recent_context_ids"]
    )

    state["candidate_contexts"] = candidates

    return state