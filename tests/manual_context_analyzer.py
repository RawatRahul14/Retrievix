# === Modules ===
import asyncio

from retrievix.agent.node.context_analyzer import context_analyzer_node


# === Test Cases ===
TEST_CASES = [
    {
        "name": "Direct follow-up",
        "topic": "Binary Search Trees",
        "summary": "Discussing BST insertion, deletion and traversal.",
        "messages": [],
        "query": "What about its time complexity?"
    },
    {
        "name": "Related concept",
        "topic": "Binary Search Trees",
        "summary": "Discussing BST operations and properties.",
        "messages": [],
        "query": "Explain AVL trees."
    },
    {
        "name": "Unrelated topic",
        "topic": "Binary Search Trees",
        "summary": "Discussing BST operations.",
        "messages": [],
        "query": "Explain portfolio diversification."
    },
    {
        "name": "Implicit reference",
        "topic": "Machine Learning Optimizers",
        "summary": "Comparing SGD and Adam optimizers.",
        "messages": [
            "We discussed SGD first, followed by Adam."
        ],
        "query": "What about the second approach?"
    },
    {
        "name": "Topic switch",
        "topic": "Machine Learning",
        "summary": "Discussing neural networks and backpropagation.",
        "messages": [],
        "query": "How do I reverse a linked list?"
    },
    {
        "name": "Unresolved reference",
        "topic": "Finance",
        "summary": "General discussion about financial markets.",
        "messages": [],
        "query": "What about the second one?"
    },
    {
        "name": "Clear continuation",
        "topic": "Python Programming",
        "summary": "Discussing Python list comprehensions.",
        "messages": [
            "We discussed list comprehensions with conditional expressions."
        ],
        "query": "Can you explain that again?"
    },
    {
        "name": "First message",
        "topic": None,
        "summary": None,
        "messages": [],
        "query": "Explain gradient descent."
    }
]


# === Test Runner ===
async def run_tests():
    for test in TEST_CASES:
        state = {
            "query": test["query"],
            "active_context": (
                {
                    "topic": test["topic"],
                    "summary": test["summary"]
                }
                if test["topic"] else None
            ),
            "recent_messages": test["messages"]
        }
        print("\nACTIVE CONTEXT:", state["active_context"])
        print("\nRECENT MESSAGES:", state["recent_messages"])
        print("\nQUERY:", state["query"])

        result = await context_analyzer_node(state)
        analysis = result["context_analysis"]

        print("\n" + "=" * 70)
        print(f"TEST: {test['name']}")
        print(f"QUERY: {test['query']}")
        print(f"Continuation: {analysis.is_continuation}")
        print(
            f"Context sufficient: "
            f"{analysis.is_active_context_sufficient}"
        )
        print(f"Confidence: {analysis.confidence:.2f}")

# === Entry Point ===
if __name__ == "__main__":
    asyncio.run(run_tests())