# === Modules ===
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger
from retrievix.agent.state import AgentState
from retrievix.agent.schemas import ContextSummary


# === Settings and Logging ===
settings = get_settings()
logger = get_logger(__name__)

# === Model ===
model = ChatOpenAI(
    model = settings.openai_model,
    temperature = 0,
    api_key = settings.openai_api_key
).with_structured_output(ContextSummary)


# === Context Summary Node ===
async def context_summary_node(
        state: AgentState
) -> AgentState:
    ## === Retrieve Context ===
    context = state.get("active_context")

    if context is None:
        raise ValueError("No active context available for summary update.")

    ## === Prepare Prompt ===
    system_prompt = """
You maintain concise summaries of conversational contexts.
Your task is to update the existing context topic and summary using the incoming user message.

Rules:
- Preserve important information from the existing summary.
- Incorporate relevant information from the incoming message.
- Keep the topic concise and specific.
- Do not introduce facts that were not provided.
- Keep the summary informative but concise.
- If the message is unrelated to the current context, do not force it into the summary.
"""

    human_prompt = f"""
Existing Topic:
{context.topic}

Existing Summary:
{context.summary}

Incoming User Message:
{state["query"]}
"""

    ## === Generate Updated Summary ===
    result = await model.ainvoke([
        SystemMessage(content = system_prompt),
        HumanMessage(content = human_prompt)
    ])

    # === Update Context ===
    context.topic = result.topic
    context.summary = result.summary

    state["active_context"] = context

    logger.info(f"Updated context summary for '{context.topic}'.")

    return state