# === Modules ===
import asyncio

from retrievix.agent.node.retrieval import retrieval_node
from retrievix.core.database import connect_database, disconnect_database


# === Test ===
async def main():
    try:
        await connect_database()

        state = {
            "query": "What is a database transaction?",
            "rewritten_query": "Explain database transactions and ACID properties."
        }

        result = await retrieval_node(state)

        print("\nRetrieved Context:")
        print(result["retrieved_context"])

        print("\nSources:")
        for source in result["sources"]:
            print(source)

        assert isinstance(result["retrieved_context"], str)
        assert isinstance(result["sources"], list)

        print("\nRetrieval node test passed!")

    finally:
        await disconnect_database()


if __name__ == "__main__":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())