# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.query_contextualizer import query_contextualizer_node
from retrievix.agent.schemas import ContextAnalysis, ContextNode


# === Test Data ===
user_id = uuid4()
session_id = uuid4()

active_context = ContextNode(
    context_id = uuid4(),
    session_id = session_id,
    user_id = user_id,
    topic = "Binary Search Trees",
    summary = "Discussed BST insertion, searching and traversal."
)


# === Test ===
async def main():
    state = {
        "query": "What about its time complexity?",
        "rewritten_query": "",
        "context_analysis": ContextAnalysis(
            is_continuation = True,
            is_active_context_sufficient = True,
            confidence = 0.95
        ),
        "active_context": active_context,
        "recent_messages": [
            {
                "role": "human",
                "content": "Explain binary search trees."
            },
            {
                "role": "ai",
                "content": "A binary search tree is a hierarchical data structure."
            }
        ]
    }

    result = await query_contextualizer_node(state)

    print("\nQuery Contextualization:")
    print(f"- Original Query: {result['query']}")
    print(f"- Rewritten Query: {result['rewritten_query']}")

    assert result["rewritten_query"]
    assert result["query"] == state["query"]

    print("\nQuery contextualization test passed!")


if __name__ == "__main__":
    asyncio.run(main())