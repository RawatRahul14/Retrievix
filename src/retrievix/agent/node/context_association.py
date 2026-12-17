# === Modules ===
from uuid import uuid4

from retrievix.core.logging import get_logger
from retrievix.agent.state import AgentState


# === Logging ===
logger = get_logger(__name__)

# === Context Association Node ===
async def context_association_node(
    state: AgentState
) -> AgentState:
    """
    Associates the incoming message with the active context.
    """
    ## === Retrieve Active Context ===
    context = state.get("active_context")

    if context is None:
        raise ValueError("No active context available for message association.")

    ## === Generate Message ID ===
    message_id = state.get("message_id") or uuid4()

    ## === Associate Message ===
    if message_id not in context.message_ids:
        context.message_ids.append(message_id)

    ## === Update Agent State ===
    state["message_id"] = message_id
    state["active_context"] = context

    logger.info(
        f"Message {message_id} associated with context {context.context_id}."
    )

    return state