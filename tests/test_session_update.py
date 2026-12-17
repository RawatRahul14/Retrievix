# === Modules ===
import asyncio
from uuid import uuid4

from retrievix.agent.node.session_update import session_update_node
from retrievix.agent.schemas import Session


# === Test Data ===
user_id = uuid4()
session_id = uuid4()
context_ids = [uuid4() for _ in range(7)]

# === Test ===
async def main():
    session = Session(
        session_id = session_id,
        user_id = user_id,
        active_context_id = context_ids[0],
        context_ids = context_ids[:3]
    )

    state = {
        "user_id": user_id,
        "session_id": session_id,
        "session": session,
        "active_context_id": context_ids[3],
        "recent_context_ids": context_ids[:3]
    }

    result = await session_update_node(state)

    updated_session = result["session"]
    recent_contexts = result["recent_context_ids"]

    print("\nSession Update:")
    print(f"- Active Context: {updated_session.active_context_id}")
    print(f"- Total Contexts: {len(updated_session.context_ids)}")
    print(f"- Recent Contexts: {len(recent_contexts)}")

    assert updated_session.active_context_id == context_ids[3]
    assert context_ids[3] in updated_session.context_ids
    assert recent_contexts[0] == context_ids[3]
    assert len(recent_contexts) <= 5

    # Test that revisiting a context moves it to the front.
    state["active_context_id"] = context_ids[1]
    result = await session_update_node(state)

    assert result["recent_context_ids"][0] == context_ids[1]
    assert result["recent_context_ids"].count(context_ids[1]) == 1

    print("\nAll session update tests passed!")

if __name__ == "__main__":
    asyncio.run(main())