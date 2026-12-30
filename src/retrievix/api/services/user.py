# === Modules ===
from uuid import uuid4

from retrievix.agent.memory.repository import MemoryRepository
from retrievix.agent.schemas import UserMemory
from retrievix.api.schemas.user import UserResponse


# === User Service ===
class UserService:

    def __init__(self, repository: MemoryRepository):
        self.repository = repository

    ## === Create User ===
    async def create_user(
        self,
        nickname: str
    ) -> UserMemory:

        return await self.repository.create_user(uuid4(), nickname=nickname)

    ## === Retrieve Users ===
    async def get_users(self) -> list[UserResponse]:

        users = await self.repository.get_users()

        responses = []

        for user in users:

            session_count = await self.repository.sessions.count_documents({
                "user_id": str(user.user_id)
            })

            responses.append(
                UserResponse(
                    user_id = user.user_id,
                    nickname = user.nickname,
                    created_at = user.created_at,
                    session_count = session_count
                )
            )

        return responses