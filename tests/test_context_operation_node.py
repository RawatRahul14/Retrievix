# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.context_operation import context_operation_node
from retrievix.agent.schemas import ContextNode, Session, ContextSelection, ContextOperation


# === Mock Context ===
user_id = uuid4()
session_id = uuid4()

active_context = ContextNode(
    context_id = uuid4(),
    session_id = session_id,
    user_id = user_id,
    topic = "Machine Learning",
    summary = "Discussing regression and classification."
)


# === Test Context Operation Node ===
async def main():

    # === Agent State ===
    state = {
        "user_id": user_id,
        "session_id": session_id,
        "session": Session(
            session_id = session_id,
            user_id = user_id,
            active_context_id = active_context.context_id,
            context_ids = [active_context.context_id]
        ),
        "active_context_id": active_context.context_id,
        "active_context": active_context,
        "available_contexts": [active_context],
        "context_selection": ContextSelection(
            operation = ContextOperation.BRANCH,
            selected_context_id = active_context.context_id,
            confidence = 0.95,
            reasoning = "Create a related subtopic."
        )
    }

    # === Execute Node ===
    result = await context_operation_node(state)

    # === Display Results ===
    context = result["active_context"]

    print("\nContext Operation:")
    print(f"- Active Context: {context.topic}")
    print(f"- Context ID: {context.context_id}")
    print(f"- Parent ID: {context.parent_id}")
    print(f"- Session Active ID: {result['session'].active_context_id}")

    # === Assertions ===
    assert context.parent_id == active_context.context_id
    assert context.context_id in active_context.children
    assert context.context_id in result["session"].context_ids
    assert result["active_context_id"] == context.context_id
    assert result["session"].active_context_id == context.context_id

    print("\nAll tests passed!")


if __name__ == "__main__":
    asyncio.run(main())