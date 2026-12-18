# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import ContextSelection, ContextOperation


# === Settings and Logging Config ===
settings = get_settings()
logger = get_logger(__name__)

# === OpenAI Model ===
model = ChatOpenAI(
    model = settings.openai_model,
    temperature = 0,
    api_key = settings.openai_api_key
).with_structured_output(ContextSelection)

def serialize_context(obj):
    """
    Serializes Pydantic models, dictionaries and lists of contexts.
    """
    if obj is None:
        return None

    if isinstance(obj, BaseModel):
        return obj.model_dump(mode = "json")

    if isinstance(obj, list):
        return [serialize_context(item) for item in obj]

    if isinstance(obj, dict):
        return obj

    raise TypeError(f"Unsupported context type: {type(obj)}")

# === Context Selection Model ===
async def context_selection_node(
        state: AgentState
) -> AgentState:
    """
    Selects the appropriate context operation.
    """

    ## === System Prompt ===
    system_prompt = """
You are the Context Selection component of Retrievix, an agentic knowledge intelligence platform with conversational memory.

Your responsibility is to determine which context an incoming user message belongs to.

Choose exactly one operation:

1. UPDATE:
Continue the active context when the incoming message naturally
belongs to the ongoing discussion.

Examples:
- Asking a follow-up question.
- Requesting further explanation.
- Asking for examples or clarification.
- Exploring a narrower concept within the current topic.
- Comparing concepts already related to the current discussion.

2. SWITCH:
Return to an existing context when the user clearly resumes
an older discussion.

3. BRANCH:
Create a separate child context when the incoming message introduces
a genuinely independent discussion that is meaningfully related
to the active context.

A narrower topic or a request for deeper explanation does NOT
automatically justify creating a branch.

4. CREATE:
Create a new context when the incoming message is unrelated
to the active context and existing candidate contexts.

DECISION RULES:

- Prefer UPDATE when the message naturally continues the active topic.
- A specific subtopic is not automatically a separate context.
- Follow-up questions should normally remain in the active context.
- Prefer SWITCH when an existing candidate is clearly the intended destination.
- Use BRANCH only when independent context tracking provides meaningful value.
- Use CREATE only when no existing context is appropriate.
- Context Analysis is supporting evidence, not an absolute instruction.
- Evaluate the actual meaning and relationship between topics.
- Never invent context IDs or select IDs not provided.
- For UPDATE, selected_context_id must be the active context ID.
- For SWITCH, selected_context_id must be an existing candidate ID.
- For BRANCH, selected_context_id must be the parent context ID.
- For CREATE, selected_context_id must be null.
- If uncertain, prefer UPDATE when the active context reasonably supports the message.

OUTPUT REQUIREMENTS:

Return a valid ContextSelection object containing:
- operation
- selected_context_id
- confidence
- reasoning
"""

    ## === Human Message ===
    human_prompt = f"""
Incoming User Message:
{state["query"]}

Active Context:
{serialize_context(state.get("active_context"))}

Context Analysis:
{serialize_context(state.get("context_analysis"))}

Candidate Contexts:
{serialize_context(state.get("candidate_contexts", []))}
"""

    # === Deterministic Decision ===
    analysis = state.get("context_analysis")
    active_context_id = state.get("active_context_id")

        # === First Message Decision ===
    if active_context_id is None and not state.get("candidate_contexts"):

        selection = ContextSelection(
            operation = ContextOperation.CREATE,
            selected_context_id = None,
            confidence = 1.0,
            reasoning = "No active or candidate context exists. A new context must be created."
        )

        state["context_selection"] = selection
        logger.info("Selected operation: CREATE")
        return state

    if (
        analysis
        and analysis.is_continuation
        and active_context_id is not None
    ):
        selection = ContextSelection(
            operation = ContextOperation.UPDATE,
            selected_context_id = active_context_id,
            confidence = analysis.confidence,
            reasoning = "The incoming message continues the active conversational topic."
        )

        state["context_selection"] = selection
        logger.info("Selected operation: UPDATE")
        return state

    # === LLM Invoke ===
    selection = await model.ainvoke([
        SystemMessage(content = system_prompt),
        HumanMessage(content = human_prompt)
    ])

    state["context_selection"] = selection
    logger.info(f"Selected operation: {selection.operation.value}")

    return state