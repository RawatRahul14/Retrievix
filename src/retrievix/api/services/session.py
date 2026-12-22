# === Modules ===
from uuid import UUID, uuid4

from retrievix.agent.memory.repository import MemoryRepository
from retrievix.agent.schemas import Session


# === Session Service ===
class SessionService:

    def __init__(self, repository: MemoryRepository):
        self.repository = repository

    ## === Create Session ===
    async def create_session(
        self,
        user_id: UUID,
        title: str | None = None
    ) -> Session:

        ## === Initialize User ===
        await self.repository.get_or_create_user(user_id)

        ## === Create Session ===
        session_id = uuid4()

        session = await self.repository.get_or_create_session(
            user_id,
            session_id
        )

        ## === Save Metadata ===
        if title:
            session.metadata = {"title": title}
            await self.repository.save_session(session)

        return session

    ## === Retrieve Session ===
    async def get_session(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> Session | None:

        return await self.repository.get_session(
            user_id = user_id,
            session_id = session_id
        )

    ## === Retrieve User Sessions ===
    async def list_sessions(
        self,
        user_id: UUID,
        cursor: str | None = None,
        limit: int = 25
    ) -> dict:

        sessions, next_cursor, has_more = (
            await self.repository.list_sessions(
                user_id = user_id,
                cursor = cursor,
                limit = limit
            )
        )

        session_data = []

        for session in sessions:
            data = session.model_dump()
            data["title"] = session.metadata.get("title")
            session_data.append(data)

        return {
            "sessions": session_data,
            "next_cursor": next_cursor,
            "has_more": has_more
        }