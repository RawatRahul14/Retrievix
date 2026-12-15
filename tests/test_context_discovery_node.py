# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.context_discovery import context_discovery_node
from retrievix.agent.schemas import ContextNode
from retrievix.agent.schemas import ContextAnalysis


# === Mock Contexts ===
contexts = [
    ContextNode(
        context_id = uuid4(),
        session_id = uuid4(),
        user_id = uuid4(),
        topic = "Binary Search Trees",
        summary = "Discussing BST insertion, deletion and traversal."
    ),
    ContextNode(
        context_id = uuid4(),
        session_id = uuid4(),
        user_id = uuid4(),
        topic = "Python Programming",
        summary = "Discussing Python functions and list comprehensions."
    ),
    ContextNode(
        context_id = uuid4(),
        session_id = uuid4(),
        user_id = uuid4(),
        topic = "Machine Learning",
        summary = "Discussing regression and classification algorithms."
    ),
    ContextNode(
        context_id = uuid4(),
        session_id = uuid4(),
        user_id = uuid4(),
        topic = "Quantitative Finance",
        summary = "Discussing probability and financial markets."
    ),
    ContextNode(
        context_id = uuid4(),
        session_id = uuid4(),
        user_id = uuid4(),
        topic = "Linked Lists",
        summary = "Discussing linked list insertion, deletion and reversal."
    )
]

# === Recent Contexts ===
recent_context_ids = [
    contexts[1].context_id,
    contexts[0].context_id
]

# === Test Context Discovery Node ===
async def main():
    # === Active Context ===
    active_context_id = contexts[2].context_id

    # === Agent State ===
    state = {
        "query": "How do I implement a linked list?",
        "active_context_id": active_context_id,
        "context_analysis": ContextAnalysis(
            is_continuation = False,
            is_active_context_sufficient = False,
            confidence = 0.95
        ),
        "available_contexts": contexts,
        "recent_context_ids": recent_context_ids
    }

    # === Execute Node ===
    result = await context_discovery_node(state)

    # === Display Results ===
    print("\nDiscovered Contexts:")
    for context in result["candidate_contexts"]:
        print(f"- {context.topic}")

    # === Assertions ===
    assert result["active_context_id"] == active_context_id

    assert all(
        context.context_id != active_context_id
        for context in result["candidate_contexts"]
    )

    assert any(
        context.topic == "Linked Lists"
        for context in result["candidate_contexts"]
    )

    print("\nAll tests passed!")

if __name__ == "__main__":
    asyncio.run(main())