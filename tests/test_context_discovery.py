# === Modules ===
from uuid import uuid4

from retrievix.agent.schemas import ContextNode
from retrievix.agent.memory.context_discovery import discover_candidate_contexts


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

# === Test Discovery ===
def test_context_discovery():
    active_context_id = contexts[2].context_id

    recent_context_ids = [
        contexts[1].context_id,
        contexts[0].context_id
    ]

    candidates = discover_candidate_contexts(
        query = "How do I implement a linked list?",
        contexts = contexts,
        active_context_id = active_context_id,
        recent_context_ids = recent_context_ids,
        recent_limit = 2
    )

    print("\nDiscovered Contexts:")

    for context in candidates:
        print(f"- {context.topic}")

    assert all(
        context.context_id != active_context_id
        for context in candidates
    )

    assert len(candidates) <= 4

    assert contexts[4].context_id in {
        context.context_id for context in candidates
    }

if __name__ == "__main__":
    test_context_discovery()