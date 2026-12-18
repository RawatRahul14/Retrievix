# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.graph import initialize_graph
from retrievix.core.database import connect_database, disconnect_database


# === Test ===
async def main():

    graph, mongo_client = await initialize_graph()

    user_id = uuid4()
    session_id = uuid4()
    message_id = uuid4()

    initial_state = {
        "user_id": user_id,
        "session_id": session_id,
        "message_id": message_id,
        "active_context_id": None,
        "query": "What are the ACID properties of database transactions?"
    }

    config = {
        "configurable": {
            "thread_id": str(session_id)
        }
    }

    try:
        await connect_database()

        result = await graph.ainvoke(
            initial_state,
            config = config
        )

        print("\nGenerated Answer:")
        print(result["answer"])

        print("\nCitations:")
        for citation in result["citations"]:
            print(citation)

        print("\nActive Context:")
        print(result.get("active_context_id"))

        assert result["answer"]
        assert isinstance(result["citations"], list)

        print("\nAgent graph integration test passed!")

    finally:
        await disconnect_database()
        await mongo_client.close()

if __name__ == "__main__":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())