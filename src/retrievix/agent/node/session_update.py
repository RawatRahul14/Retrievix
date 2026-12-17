# === Modules ===
from retrievix.core.logging import get_logger
from retrievix.agent.state import AgentState


# === Logging ===
logger = get_logger(__name__)

# === Session Update Node ===
async def session_update_node(
        state: AgentState
) -> AgentState:
    ## === Retrieve Session ===
    session = state.get("session")

    if session is None:
        raise ValueError("No active session available.")

    active_context_id = state.get("active_context_id")

    if active_context_id is None:
        raise ValueError("No active context available.")

    ## === Update Active Context ===
    session.active_context_id = active_context_id

    ## === Update Session Contexts ===
    if active_context_id not in session.context_ids:
        session.context_ids.append(active_context_id)

    ## === Update Recent Contexts ===
    recent_context_ids = state.get("recent_context_ids", [])

    if active_context_id in recent_context_ids:
        recent_context_ids.remove(active_context_id)

    recent_context_ids.insert(0, active_context_id)

    ## Keep the most recent five contexts.
    recent_context_ids = recent_context_ids[:5]

    # === Update Agent State ===
    state["session"] = session
    state["recent_context_ids"] = recent_context_ids

    logger.info(f"Session updated. Active context: {active_context_id}")

    return state