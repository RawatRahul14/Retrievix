# === Modules ===
from retrievix.agent.state import AgentState


# === Insufficient Evidence ===
async def insufficient_evidence_node(
        state: AgentState
) -> AgentState:
    """
    When there's not enough context for answer generation
    """
    state["answer"] = (
        "I couldn't find sufficient information in the available "
        "documents to answer your question reliably. "
        "Try rephrasing your question or uploading a relevant document."
    )

    state["citations"] = []

    return state