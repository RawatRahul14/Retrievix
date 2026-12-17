# === Modules ===
from retrievix.core.logging import get_logger

from retrievix.agent.state import AgentState
from retrievix.agent.services.context_operations import execute_context_operation


# === Logging ===
logger = get_logger(__name__)

# === Context Operation Node ===
async def context_operation_node(
    state: AgentState
) -> AgentState:
    """
    Executes the selected context operation and updates agent state.
    """

    ## === Retrieve State ===
    selection = state["context_selection"]
    session = state["session"]
    contexts = state.get("available_contexts", [])
    user_id = state["user_id"]

    # === Execute Context Operation ===
    session, contexts, context = execute_context_operation(
        selection = selection,
        session = session,
        contexts = contexts,
        user_id = user_id
    )

    # === Update Agent State ===
    state["session"] = session
    state["available_contexts"] = contexts
    state["active_context_id"] = context.context_id
    state["active_context"] = context

    logger.info(
        f"Context operation '{selection.operation.value}' executed "
        f"for context '{context.topic}'."
    )

    return state