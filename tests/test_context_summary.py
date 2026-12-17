# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.context_summary import context_summary_node
from retrievix.agent.schemas import ContextNode


# === Test Data ===
user_id = uuid4()
session_id = uuid4()

active_context = ContextNode(
    context_id = uuid4(),
    session_id = session_id,
    user_id = user_id,
    topic = "Machine Learning",
    summary = "Discussing regression and classification algorithms."
)

# === Test ===
async def main():
    state = {
        "user_id": user_id,
        "session_id": session_id,
        "active_context_id": active_context.context_id,
        "active_context": active_context,
        "query": "Explain how gradient descent optimizes model parameters."
    }

    result = await context_summary_node(state)
    context = result["active_context"]

    print("\nUpdated Context:")
    print(f"- Topic: {context.topic}")
    print(f"- Summary: {context.summary}")

    assert context.topic
    assert context.summary
    assert "gradient descent" in context.summary.lower()

    print("\nAll context summary tests passed!")


if __name__ == "__main__":
    asyncio.run(main())