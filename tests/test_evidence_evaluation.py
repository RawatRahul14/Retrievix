# === Modules ===
import asyncio

from retrievix.agent.node.evidence_evaluation import evidence_evaluation_node


# === Test ===
async def main():
    state = {
        "query": "What are the ACID properties of database transactions?",
        "rewritten_query": "Explain the ACID properties of database transactions.",
        "retrieved_context": """
        ACID transactions guarantee reliable database operations.

        Atomicity ensures that a transaction is completed entirely
        or not at all.

        Consistency ensures that a transaction moves the database
        from one valid state to another.

        Isolation ensures that concurrent transactions do not
        interfere with each other.

        Durability ensures that committed changes persist even
        after a system failure.
        """
    }

    result = await evidence_evaluation_node(state)

    print("\nEvidence Evaluation:")
    print(f"- Query: {result['query']}")
    print(f"- Sufficient: {result['is_sufficient']}")

    assert result["is_sufficient"] is True

    print("\nEvidence evaluation test passed!")


if __name__ == "__main__":
    asyncio.run(main())