# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from retrievix.core.config import get_settings
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import QueryRewrite


# === Configuration ===
settings = get_settings()

llm = ChatOpenAI(
    model = settings.openai_model,
    temperature = 0,
    api_key = settings.openai_api_key
).with_structured_output(QueryRewrite)

# === Query Contextualizer ===
async def query_contextualizer_node(state: AgentState) -> AgentState:
    state.setdefault("rewritten_query", state["query"])

    query = state["query"]
    active_context = state.get("active_context")
    context_analysis = state.get("context_analysis")
    recent_messages = state.get("recent_messages", [])

    ## === Skip rewriting when the query is self-contained. ===
    if (
        not context_analysis
        or not context_analysis.is_continuation
        or not active_context
    ):
        return state

    ## === Extract active context information. ===
    if hasattr(active_context, "model_dump"):
        active_context = active_context.model_dump(mode="json")

    topic = active_context.get("topic", "")
    summary = active_context.get("summary", "")

    ## === Prepare recent conversation history. ===
    history = []
    for message in recent_messages:
        if isinstance(message, dict):
            role = message.get("role", "unknown")
            content = message.get("content", "")
        else:
            role = getattr(message, "type", "unknown")
            content = getattr(message, "content", "")

        history.append(f"{role}: {content}")

    conversation = "\n".join(history)

    ## === Prompt ===
    messages = [
        SystemMessage(
            content = """
            You are a query contextualization component.

            Your task is to rewrite the user's latest query into a
            standalone search query using the supplied conversation
            history and active context.

            Rules:
            - Preserve the original intent.
            - Resolve pronouns and ambiguous references using context.
            - Include relevant technical terminology where appropriate.
            - Do not answer the query.
            - Do not introduce information that is not supported by the conversation.
            - If the query is already sufficiently clear, preserve it.
            - Return only the rewritten query.
            """
        ),
        HumanMessage(
            content = f"""
            Active topic:
            {topic}

            Context summary:
            {summary}

            Recent conversation:
            {conversation}

            Latest user query:
            {query}
            """
        )
    ]

    ## === Query Rewriting ===
    result = await llm.ainvoke(messages)
    state["rewritten_query"] = result.rewritten_query.strip()

    return state