# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from retrievix.core.config import get_settings
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import EvidenceEvaluation


# === Configuration ===
settings = get_settings()

llm = ChatOpenAI(
    model = settings.openai_model,
    temperature = 0,
    api_key = settings.openai_api_key
).with_structured_output(EvidenceEvaluation)

# === Evidence Evaluation ===
async def evidence_evaluation_node(
        state: AgentState
) -> AgentState:
    """
    Checks if the existing retrieved data is enough or not.
    """
    query = state.get("rewritten_query") or state["query"]
    context = state.get("retrieved_context", "")

    if not context.strip():
        return state

    messages = [
        SystemMessage(
            content = """
You are an evidence evaluation component.

Determine whether the retrieved context contains enough
relevant and reliable information to answer the user's query.

Rules:
- Evaluate evidence relevance, not just keyword overlap.
- The evidence must directly support the answer.
- Partial or unrelated evidence is insufficient.
- Do not use external knowledge.
- Be conservative when evidence is ambiguous.
            """
        ),
        HumanMessage(
            content = f"""
User query:
{query}

Retrieved evidence:
{context}
"""
        )
    ]

    result = await llm.ainvoke(messages)

    state["is_sufficient"] = result.is_sufficient

    return state