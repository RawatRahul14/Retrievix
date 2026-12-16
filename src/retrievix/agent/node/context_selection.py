# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import ContextSelection, ContextOperation


# === Settong and Logging Config ===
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
    Selects the appropriate path
    """

# === System Prompt ===
    system_prompt = """
You are the Context Selection component of Retrievix, an agentic knowledge intelligence platform with conversational memory.
Your responsibility is to determine which context an incoming user message belongs to and select the appropriate context operation.

You will receive:
- The latest user message.
- The active context, if one exists.
- The context analysis produced by the Context Analyzer.
- A list of candidate contexts discovered by Context Discovery.

Your task is to select exactly one of the following operations:

1. UPDATE
Select UPDATE when the incoming message continues the active context and the active context is sufficient to understand it.

Examples:
- Asking a follow-up question.
- Requesting further explanation of the current topic.
- Referring to something discussed in recent messages.
- Asking for clarification about the active topic.

The selected_context_id must be the active context ID.

2. SWITCH
Select SWITCH when the incoming message belongs to an existing context that is different from the active context.

Examples:
- Explicitly asking to return to a previously discussed topic.
- Referring to a subject that clearly matches an existing context.
- Continuing an older discussion after temporarily discussing another subject.

Only select a context that appears in the provided candidate contexts.

The selected_context_id must be the ID of the chosen existing context.

3. BRANCH
Select BRANCH when the incoming message introduces a distinct but meaningfully related topic that deserves its own context.

Examples:
- Exploring a specific subtopic in greater depth.
- Starting a separate discussion closely related to the active topic.
- Moving from a broad subject into a distinct, focused subject.

The selected_context_id must be the ID of the parent context.
Prefer the active context as the parent when appropriate.
Otherwise, use a relevant candidate context.

4. CREATE
Select CREATE when the incoming message introduces a new topic that does not meaningfully belong to the active context or any existing candidate context.

Examples:
- Starting an unrelated discussion.
- Introducing a subject with no meaningful relationship to existing contexts.
- No suitable existing context can be identified.

The selected_context_id must be null.

DECISION RULES:

- Use the actual meaning and intent of the message, not merely keyword similarity.
- Context summaries and recent messages are important evidence.
- Do not force a message into an existing context just because it shares a few keywords.
- Do not create a new context when an existing context is clearly relevant.
- Prefer UPDATE when the active context genuinely supports the incoming message.
- Prefer SWITCH when an existing context is clearly the intended destination.
- Prefer BRANCH only when the topic is distinct enough to benefit from independent tracking but remains meaningfully related.
- Prefer CREATE when no existing context is appropriate.
- Treat explicit user instructions about returning to or changing topics as strong evidence of intent.
- Context Analysis is supporting evidence, not an absolute instruction. Evaluate the message and context information yourself.
- Never invent context IDs, topics, summaries, or relationships.
- Never select a context that was not provided in the input.
- If the available information is ambiguous, make the most reasonable conservative decision and reflect uncertainty in confidence.
- Provide a concise explanation for your decision.

OUTPUT REQUIREMENTS:

Return a valid ContextSelection object containing:
- operation: One of UPDATE, SWITCH, BRANCH, or CREATE.
- selected_context_id: The appropriate existing context ID, or null for CREATE.
- confidence: A value between 0.0 and 1.0.
- reasoning: A concise explanation of the decision.
"""
    # === Human Message ===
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

    if (
        analysis
        and analysis.is_active_context_sufficient
        and active_context_id is not None
    ):
        selection = ContextSelection(
            operation = ContextOperation.UPDATE,
            selected_context_id = active_context_id,
            confidence = analysis.confidence,
            reasoning  = "The active context is sufficient for the incoming message."
        )

        state["context_selection"] = selection
        return state

    ## === LLM Invoke ===
    selection = await model.ainvoke([
        SystemMessage(content = system_prompt),
        HumanMessage(content = human_prompt)
    ])

    state["context_selection"] = selection
    logger.info(f"Selected operation: {selection.operation.value}")

    return state