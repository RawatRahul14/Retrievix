# === Python Modules ===
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.mongodb import AsyncMongoDBSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from pymongo import AsyncMongoClient

# === Configuration ===
from retrievix.core.config import get_settings
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import ContextNode, ContextAnalysis, ContextOperation, ContextSelection, Session

# === Context Management Nodes ===
from retrievix.agent.node.context_analyzer import context_analyzer_node
from retrievix.agent.node.context_discovery import context_discovery_node
from retrievix.agent.node.context_selection import context_selection_node
from retrievix.agent.node.context_operation import context_operation_node
from retrievix.agent.node.context_association import context_association_node
from retrievix.agent.node.context_summary import context_summary_node
from retrievix.agent.node.session_update import session_update_node

from retrievix.agent.node.query_contextualizer import query_contextualizer_node
from retrievix.agent.node.retrieval import retrieval_node
from retrievix.agent.node.evidence_evaluation import evidence_evaluation_node
from retrievix.agent.node.answer_generation import answer_generation_node
from retrievix.agent.node.insufficient_evidence import insufficient_evidence_node


# === Settings ===
settings = get_settings()

# === Conditional Edge ===
# === Conditional Routing ===
def route_context_analysis(state: AgentState) -> str:
    """
    Routes execution based on active context sufficiency.

    Skips context discovery when the active context is sufficient.
    Otherwise, proceeds to context discovery.
    """

    if state["context_analysis"].is_active_context_sufficient:
        return "context_selection"

    return "context_discovery"

# === Answer Routing ===
def route_evidence(state: AgentState) -> str:
    if state["is_sufficient"]:
        return "answer_generation"

    return "insufficient_evidence"

# === Graph Builder ===
def build_graph(checkpointer):

    workflow = StateGraph(AgentState)

    # === Context Management ===
    workflow.add_node("context_analyzer", context_analyzer_node)
    workflow.add_node("context_discovery", context_discovery_node)
    workflow.add_node("context_selection", context_selection_node)
    workflow.add_node("context_operation", context_operation_node)
    workflow.add_node("context_association", context_association_node)
    workflow.add_node("context_summary", context_summary_node)
    workflow.add_node("session_update", session_update_node)

    workflow.add_node("query_contextualizer", query_contextualizer_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("evidence_evaluation", evidence_evaluation_node)
    workflow.add_node("answer_generation", answer_generation_node)
    workflow.add_node("insufficient_evidence", insufficient_evidence_node)

    # === Entry Point ===
    workflow.set_entry_point("context_analyzer")

    # === Context Management Flow ===
    workflow.add_conditional_edges(
        "context_analyzer",
        route_context_analysis,
        {
            "context_discovery": "context_discovery",
            "context_selection": "context_selection"
        }
    )
    workflow.add_edge("context_discovery", "context_selection")
    workflow.add_edge("context_selection", "context_operation")
    workflow.add_edge("context_operation", "context_association")
    workflow.add_edge("context_association", "context_summary")
    workflow.add_edge("context_summary", "session_update")
    workflow.add_edge("session_update", "query_contextualizer")
    workflow.add_edge("query_contextualizer", "retrieval")
    workflow.add_edge("retrieval", "evidence_evaluation")
    workflow.add_conditional_edges(
        "evidence_evaluation",
        route_evidence,
        {
            "answer_generation": "answer_generation",
            "insufficient_evidence": "insufficient_evidence"
        }
    )
    workflow.add_edge("answer_generation", END)
    workflow.add_edge("insufficient_evidence", END)

    return workflow.compile(checkpointer = checkpointer)

# === Graph Initialization ===
async def initialize_graph():

    mongo_client = AsyncMongoClient(settings.mongodb_url)

    checkpointer = AsyncMongoDBSaver(
        client = mongo_client,
        db_name = settings.mongodb_database,
        checkpoint_collection_name = "retrievix_checkpoints",
        writes_collection_name = "retrievix_checkpoint_writes"
    )

    # === Checkpoint Serialization ===
    checkpointer.serde = JsonPlusSerializer(
        allowed_msgpack_modules = [
            ContextNode,
            ContextAnalysis,
            ContextOperation,
            ContextSelection,
            Session
        ]
    )

    graph = build_graph(checkpointer)

    return graph, mongo_client