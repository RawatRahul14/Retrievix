# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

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
    Analyzes whether the current context is sufficient.
    """

    ## === Initialize State Variables ===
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
    state.setdefault("context_selection", None)
    state.setdefault("context_analysis", None)
    state.setdefault("retrieved_context", "")
    state.setdefault("sources", [])
    state.setdefault("answer", "")
    state.setdefault("citations", [])

    ## === Context Analysis ===
    if not state.get("active_context"):
        state["context_analysis"] = ContextAnalysis(
            is_continuation = False,
            is_active_context_sufficient = False,
            confidence = 1.0
        )
        return state

    ## === Prompts ===
    system_prompt = """
You are the Context Analyzer for Retrievix, an agentic knowledge intelligence platform with conversational memory.

Your responsibility is to determine whether the latest user query belongs
to the currently active conversational context.

Analyze two separate properties:

1. CONTINUATION
Determine whether the query is topically or conversationally connected
to the active context.

2. CONTEXT SUFFICIENCY
Determine whether the active context provides enough conversational
information to understand the query.

IMPORTANT DISTINCTIONS:

A new concept within an existing topic is still a continuation.
A more specific question does not automatically represent a new context.

Examples:

Active Context:
Topic: Machine Learning
Summary: Discussing machine learning fundamentals.

Query:
"Explain how gradient descent works in linear regression."

Continuation: TRUE
Sufficient: TRUE

Reason: Gradient descent in linear regression is a natural subtopic
of machine learning.

Active Context:
Topic: Gradient Descent in Linear Regression

Query:
"What is the difference between batch and stochastic gradient descent?"

Continuation: TRUE
Sufficient: TRUE

Reason: Both are gradient descent methods and directly extend
the existing discussion.

Active Context:
Topic: Machine Learning

Query:
"Explain backpropagation."

Continuation: TRUE
Sufficient: TRUE

Reason: Backpropagation is a related machine learning concept.

Active Context:
Topic: Machine Learning

Query:
"Find me restaurants in Chandigarh."

Continuation: FALSE
Sufficient: FALSE

Reason: The query introduces an unrelated subject.

DECISION RULES:

- Consider the active context topic and summary.
- Consider recent messages when available.
- Treat explanations, examples, comparisons, and deeper exploration of related concepts as continuations.
- Do not require explicit references such as "it" or "that" for a query to qualify as a continuation.
- Do not classify a query as unrelated merely because it introduces a new technical term.
- A query can be a continuation even if it introduces a narrower or more specific subject.
- Do not confuse missing factual knowledge with missing conversational context.
- Continuation and sufficiency are separate decisions.
- If the query is clearly unrelated, both should be false.
- If the relationship is reasonably clear, prefer continuation.
- Never invent previous discussions or context.
- Confidence must reflect certainty in the classification.

Return only the structured ContextAnalysis output.
"""

    # === Human Message ===
    human_prompt = f"""
ACTIVE CONTEXT TOPIC:
{state['active_context'].topic}

ACTIVE CONTEXT SUMMARY:
{state['active_context'].summary}

RECENT CONVERSATION:
{state['recent_messages']}

LATEST USER QUERY:
{state['query']}

Determine whether the query continues the active topic
and whether the active context is sufficient to interpret it.
"""

    # === LLM Invoke ===
    analysis = await model.ainvoke([
        SystemMessage(content = system_prompt),
        HumanMessage(content = human_prompt)
    ])

    state["context_analysis"] = analysis

    return state