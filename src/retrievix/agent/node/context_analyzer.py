# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from uuid import UUID

from retrievix.core.config import get_settings
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import ContextAnalysis


# === Config Settings ===
settings = get_settings()

## === Model ===
model = ChatOpenAI(
    model = settings.openai_model,
    temperature = 0,
    api_key = settings.openai_api_key
).with_structured_output(ContextAnalysis)

# === Context Analyzer Agent ===
async def context_analyzer_node(
    state: AgentState
) -> AgentState:
    """
    Analyzes if the current context is sufficient.
    """

    # === Initialize State Variables ===
    state.setdefault("rewritten_query", "")
    state.setdefault("active_context", None)
    state.setdefault("recent_messages", [])
    state.setdefault("candidate_contexts", [])
    state.setdefault("retrieved_context", "")
    state.setdefault("sources", [])
    state.setdefault("is_sufficient", False)
    state.setdefault("answer", "")
    state.setdefault("citations", [])
    state.setdefault("conversation", [])
    state.setdefault("available_contexts", [])
    state.setdefault("recent_context_ids", [])
    state.setdefault("candidate_contexts", [])
    state.setdefault("context_selection", None)
    state.setdefault("context_analysis", None)

    ## === Context Analysis ===
    if not state.get("active_context"):
        state["context_analysis"] = ContextAnalysis(
            is_continuation = False,
            is_active_context_sufficient = False,
            confidence = 1.0
        )
        return state

    ## ===  Prompts ===
    system_prompt = """
        You are the Context Analyzer for Retrievix, an agentic knowledge intelligence platform with conversational memory.

        Your responsibility is to determine whether the user's latest query belongs to the currently active conversation context and whether 
        that context provides sufficient conversational information to interpret the query.

        Analyze the following:

        1. CONTINUATION
        Determine whether the latest query continues the active topic or refers to something discussed in the active context.

        2. CONTEXT SUFFICIENCY
        Determine whether the active context contains enough conversational information to understand the user's query.

        Rules:
        - Consider the active context topic, summary, and recent messages.
        - Resolve implicit references such as "it", "that", "those", "what about the other one", and similar expressions.
        - Do not assume that every new query belongs to the active context.
        - A query can continue the same topic while still lacking sufficient conversational context.
        - Do not confuse missing factual knowledge with missing conversational context.
        - A completely new and unrelated topic is not a continuation.
        - If there is no active context, continuation and active-context sufficiency must both be false.
        - Be conservative when the relationship is ambiguous.
        - Never invent previous discussions or context.
        - Confidence must reflect how certain you are about your classification.

        Return only the structured ContextAnalysis output.
        """

    human_prompt = f"""
        ACTIVE CONTEXT TOPIC:
        {state["active_context"]["topic"]}

        ACTIVE CONTEXT SUMMARY:
        {state["active_context"]["summary"]}

        RECENT CONVERSATION:
        {state["recent_messages"]}

        LATEST USER QUERY:
        {state["query"]}

        Analyze whether the latest query continues the active context
        and whether the available context is sufficient to interpret it.
    """

    ## === LLM Invoke ===
    analysis = await model.ainvoke([
        SystemMessage(content = system_prompt),
        HumanMessage(content = human_prompt)
    ])

    state["context_analysis"] = analysis

    return state