# === Modules ===
import asyncio

from retrievix.agent.node.answer_generation import answer_generation_node
from retrievix.retrieval.schemas import RetrievalResult


# === Test ===
async def main():
    sources = [
        RetrievalResult(
            id = 1,
            document_id = 1,
            filename = "unit-III TRANSACTION.pdf",
            chunk_index = 0,
            text = """
            ACID transactions guarantee reliable database operations.
            Atomicity ensures that a transaction is completed entirely
            or not at all.
            """,
            page_numbers = [12],
            similarity = 0.85,
            reranker_score = 0.92
        ),
        RetrievalResult(
            id = 2,
            document_id = 1,
            filename = "unit-III TRANSACTION.pdf",
            chunk_index = 1,
            text = """
            Consistency ensures that a transaction moves the database
            from one valid state to another.
            Isolation prevents concurrent transactions from interfering.
            Durability ensures committed changes persist after system failure.
            """,
            page_numbers = [13],
            similarity = 0.82,
            reranker_score = 0.89
        )
    ]

    state = {
        "query": "What are the ACID properties?",
        "rewritten_query": "Explain the ACID properties of database transactions.",
        "is_sufficient": True,
        "sources": sources
    }

    result = await answer_generation_node(state)

    print("\nGenerated Answer:")
    print(result["answer"])

    print("\nCitations:")
    for citation in result["citations"]:
        print(citation)

    assert isinstance(result["answer"], str)
    assert result["answer"].strip()
    assert isinstance(result["citations"], list)

    print("\nAnswer generation test passed!")


if __name__ == "__main__":
    asyncio.run(main())