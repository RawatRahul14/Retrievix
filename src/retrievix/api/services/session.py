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
        metadata: dict | None = None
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
        if metadata:
            session.metadata = metadata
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