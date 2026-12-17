# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.context_association import context_association_node
from retrievix.agent.schemas import ContextNode


# === Test Data ===
user_id = uuid4()
session_id = uuid4()

active_context = ContextNode(
    context_id = uuid4(),
    session_id = session_id,
    user_id = user_id,
    topic = "Machine Learning",
    summary = "Discussing regression and classification."
)

# === Test ===
async def main():
    state = {
        "user_id": user_id,
        "session_id": session_id,
        "active_context_id": active_context.context_id,
        "active_context": active_context,
        "query": "Explain gradient descent."
    }

    result = await context_association_node(state)

    context = result["active_context"]
    message_id = result["message_id"]

    print("\nContext Association:")
    print(f"- Context: {context.topic}")
    print(f"- Message ID: {message_id}")
    print(f"- Associated Messages: {len(context.message_ids)}")

    assert message_id in context.message_ids
    assert len(context.message_ids) == 1

    # Ensure repeated execution does not duplicate the message.
    await context_association_node(result)

    assert len(context.message_ids) == 1

    print("\nAll context association tests passed!")

if __name__ == "__main__":
    asyncio.run(main())