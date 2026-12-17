
# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.graph import initialize_graph
from retrievix.agent.schemas import Session, ContextNode


# === Main Test ===
async def main():

    graph, mongo_client = await initialize_graph()

    user_id = uuid4()
    session_id = uuid4()
    context_id = uuid4()

    config = {
        "configurable": {
            "thread_id": str(session_id)
        }
    }

    try:
        # === Initial Context ===
        context = ContextNode(
            context_id=context_id,
            session_id=session_id,
            user_id=user_id,
            topic="Machine Learning",
            summary="Discussing machine learning fundamentals."
        )

        session = Session(
            session_id=session_id,
            user_id=user_id,
            active_context_id=context_id,
            context_ids=[context_id]
        )

        # === First Message ===
        initial_state = {
            "user_id": user_id,
            "session_id": session_id,
            "session": session,
            "active_context_id": context_id,
            "active_context": context,
            "available_contexts": [context],
            "recent_context_ids": [context_id],
            "recent_messages": [],
            "message_id": uuid4(),
            "query": "Explain how gradient descent works in linear regression.",
            "conversation": []
        }

        result = await graph.ainvoke(
            initial_state,
            config=config
        )

        print("\n=== First Invocation ===")
        print("Topic:", result["active_context"].topic)
        print("Summary:", result["active_context"].summary)
        print("Message IDs:", result["active_context"].message_ids)
        print("Active Context ID:", result["active_context_id"])
        assert isinstance(result["active_context"], ContextNode)

        assert result["active_context"] is not None
        assert result["active_context"].summary
        assert len(result["active_context"].message_ids) == 1

        first_context_id = result["active_context_id"]

        # === Second Message ===
        second_state = {
            "message_id": uuid4(),
            "query": "What is the difference between batch and stochastic gradient descent?"
        }

        result2 = await graph.ainvoke(
            second_state,
            config=config
        )

        print("\n=== Second Invocation ===")
        print("Topic:", result2["active_context"].topic)
        print("Summary:", result2["active_context"].summary)
        print("Message IDs:", result2["active_context"].message_ids)
        print("Active Context ID:", result2["active_context_id"])
        assert isinstance(result2["active_context"], ContextNode)

        # === Context Selection Diagnostics ===
        print("\n=== Context Selection Diagnostics ===")
        print("Operation:", result2["context_selection"].operation)
        print("Selected Context:", result2["context_selection"].selected_context_id)
        print("Analysis:", result2["context_analysis"])
        print("Previous Context ID:", first_context_id)
        print("Current Context ID:", result2["active_context_id"])

        for ctx in result2["available_contexts"]:
            print(
                f"Context: {ctx.topic} | "
                f"ID: {ctx.context_id} | "
                f"Messages: {len(ctx.message_ids)}"
            )

        assert result2["active_context"] is not None
        assert result2["active_context"].summary
        assert result2["active_context_id"] == result2["active_context"].context_id

        # === Persistence Verification ===
        restored_state = await graph.aget_state(config)

        assert restored_state.values["active_context_id"] == result2["active_context_id"]
        assert restored_state.values["active_context"].context_id == result2["active_context_id"]
        assert isinstance(restored_state.values["active_context"], ContextNode)

        print("\nMongoDB checkpoint persistence verified!")
        print("All workflow tests passed!")

    finally:
        await mongo_client.close()


if __name__ == "__main__":
    asyncio.run(main())