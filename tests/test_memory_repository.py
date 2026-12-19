# === Modules ===
import asyncio
from uuid import uuid4

from pymongo import AsyncMongoClient

from retrievix.core.config import get_settings
from retrievix.agent.memory.repository import MemoryRepository


# === Settings ===
settings = get_settings()


# === Test Memory Repository ===
async def test_memory_repository():

    client = AsyncMongoClient(settings.mongodb_url)
    database_name = f"retrievix_test_{uuid4().hex[:16]}"
    database = client[database_name]

    repository = MemoryRepository(database)

    try:
        await repository.initialize_indexes()

        # === Test User ===
        user_id = uuid4()

        user = await repository.get_or_create_user(user_id)

        assert user.user_id == user_id

        # === Test Session ===
        session_id = uuid4()

        session = await repository.get_or_create_session(
            user_id = user_id,
            session_id = session_id
        )

        assert session.session_id == session_id

        # === Test Context ===
        context_id = uuid4()

        from retrievix.agent.schemas import ContextNode

        context = ContextNode(
            context_id = context_id,
            session_id = session_id,
            user_id = user_id,
            topic = "MongoDB Testing",
            summary = "Testing application memory persistence."
        )

        await repository.save_context(context)

        contexts = await repository.get_contexts(
            user_id = user_id,
            session_id = session_id
        )

        assert len(contexts) == 1
        assert contexts[0].context_id == context_id

        # === Test Message ===
        message_id = await repository.save_message(
            user_id = user_id,
            session_id = session_id,
            context_id = context_id,
            role = "user",
            content = "Test message."
        )

        messages = await repository.get_recent_messages(
            session_id = session_id,
            context_id = context_id
        )

        assert len(messages) == 1
        assert messages[0]["message_id"] == str(message_id)

        # === Test Session Persistence ===
        session.active_context_id = context_id
        session.context_ids.append(context_id)

        await repository.save_session(session)

        restored_session = await repository.get_or_create_session(
            user_id = user_id,
            session_id = session_id
        )

        assert restored_session.active_context_id == context_id

        print("All MongoDB repository tests passed.")

    finally:
        await client.close()

# === Execution ===
if __name__ == "__main__":
    asyncio.run(test_memory_repository())