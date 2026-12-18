# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from retrievix.core.config import get_settings
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import GeneratedAnswer


# === Configuration ===
settings = get_settings()

llm = ChatOpenAI(
    model = settings.openai_model,
    temperature = 0,
    api_key = settings.openai_api_key
).with_structured_output(GeneratedAnswer)

# === Answer Generation ===
async def answer_generation_node(
        state: AgentState
) -> AgentState:
    """
    Generates Answers based on the retrieved data.
    """
    ## === If there's no sufficient data available ===
    if not state.get("is_sufficient", False):
        return state

    query = state.get("rewritten_query") or state["query"]
    sources = state.get("sources", [])

    ## === Source Formatting ===
    evidence = []

    for source in sources:
        evidence.append(
            f"""
            Chunk ID: {source.id}
            Document: {source.filename}
            Pages: {source.page_numbers}
            Content:
            {source.text}
            """
        )

    context = "\n".join(evidence)

    # === Prompt ===
    messages = [
        SystemMessage(
            content = """
You are an answer generation component.

Answer the user's query using only the provided evidence.

Rules:
- Do not use external knowledge.
- Do not invent or assume information.
- Cite supporting claims inline using [chunk_id].
- Only cite chunk IDs present in the evidence.
- If evidence does not support a claim, do not include it.
- Provide a clear and well-structured answer.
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

    # === Generation ===
    result = await llm.ainvoke(messages)

    valid_ids = {source.id for source in sources}

    state["answer"] = result.answer
    state["citations"] = [
        {
            "chunk_id": source.id,
            "document_id": source.document_id,
            "filename": source.filename,
            "page_numbers": source.page_numbers
        }
        for source in sources
        if source.id in result.cited_chunk_ids
        and source.id in valid_ids
    ]

    return state