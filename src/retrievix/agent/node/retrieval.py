# === Modules ===
from retrievix.agent.state import AgentState
from retrievix.retrieval.pipeline import retrieve_context


# === Retrieval Node ===
async def retrieval_node(
        state: AgentState
) -> AgentState:
    """
    Retrieved related documents from the retriever
    """
    search_query = state.get("rewritten_query") or state["query"]

    ## === Retrieving the data ===
    retrieved = await retrieve_context(
        search_query = search_query,
        document_ids = state.get("document_ids", [])
    )

    state["retrieved_context"] = retrieved.context_text
    state["sources"] = retrieved.sources

    return state
