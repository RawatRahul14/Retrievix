# === Modules ===
from datetime import datetime, timezone
from uuid import UUID, uuid4

from pymongo import ASCENDING, DESCENDING

from retrievix.agent.schemas import UserMemory, Session, ContextNode


# === MongoDB Collections ===
class MemoryRepository:

    def __init__(self, database):
        self.users = database["users"]
        self.sessions = database["sessions"]
        self.contexts = database["contexts"]
        self.messages = database["messages"]

    ## === Index Initialization ===
    async def initialize_indexes(self):

        await self.users.create_index(
            [("user_id", ASCENDING)],
            unique = True
        )

        await self.sessions.create_index(
            [("session_id", ASCENDING)],
            unique = True
        )

        await self.sessions.create_index(
            [("user_id", ASCENDING)]
        )

        await self.contexts.create_index(
            [("context_id", ASCENDING)],
            unique = True
        )

        await self.contexts.create_index(
            [
                ("user_id", ASCENDING),
                ("session_id", ASCENDING)
            ]
        )

        await self.messages.create_index(
            [("message_id", ASCENDING)],
            unique = True
        )

        await self.messages.create_index(
            [
                ("session_id", ASCENDING),
                ("created_at", DESCENDING)
            ]
        )

    ## === User Operations ===
    async def get_or_create_user(
        self,
        user_id: UUID
    ) -> UserMemory:

        user_id = str(user_id)

        await self.users.update_one(
            {"user_id": user_id},
            {
                "$setOnInsert": {
                    "_id": user_id,
                    "user_id": user_id,
                    "metadata": {}
                }
            },
            upsert = True
        )

        document = await self.users.find_one(
            {"user_id": user_id}
        )

        return UserMemory.model_validate(document)

    ## === Session Operations ===
    async def get_or_create_session(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> Session:

        user_id = str(user_id)
        session_id = str(session_id)

        await self.sessions.update_one(
            {"session_id": session_id},
            {
                "$setOnInsert": {
                    "_id": session_id,
                    "session_id": session_id,
                    "user_id": user_id,
                    "active_context_id": None,
                    "context_ids": [],
                    "metadata": {}
                }
            },
            upsert = True
        )

        document = await self.sessions.find_one(
            {"session_id": session_id}
        )

        session = Session.model_validate(document)

        if session.user_id != UUID(user_id):
            raise ValueError("Session does not belong to this user.")

        return session

    ## === Retrieve Session ===
    async def get_session(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> Session | None:

        document = await self.sessions.find_one({
            "user_id": str(user_id),
            "session_id": str(session_id)
        })

        if document is None:
            return None

        return Session.model_validate(document)

    async def save_session(
        self,
        session: Session
    ) -> None:

        document = session.model_dump(mode = "json")
        document["_id"] = str(session.session_id)

        await self.sessions.replace_one(
            {"session_id": str(session.session_id)},
            document,
            upsert = True
        )

    ## === Context Operations ===
    async def get_contexts(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> list[ContextNode]:

        cursor = self.contexts.find({
            "user_id": str(user_id),
            "session_id": str(session_id)
        })

        documents = await cursor.to_list(length = None)

        return [
            ContextNode.model_validate(document)
            for document in documents
        ]

    async def save_context(
        self,
        context: ContextNode
    ) -> None:

        document = context.model_dump(mode = "json")
        document["_id"] = str(context.context_id)

        await self.contexts.replace_one(
            {"context_id": str(context.context_id)},
            document,
            upsert = True
        )

    async def save_message(
        self,
        user_id: UUID,
        session_id: UUID,
        context_id: UUID | None,
        role: str,
        content: str,
        message_id: UUID | None = None,
        sources: list | None = None,
        citations: list | None = None,
        active_context: dict | None = None
    ) -> tuple[UUID, datetime]:

        message_id = message_id or uuid4()

        document = {
            "_id": str(message_id),
            "message_id": str(message_id),
            "user_id": str(user_id),
            "session_id": str(session_id),
            "context_id": str(context_id) if context_id else None,
            "role": role,
            "content": content,
            "created_at": datetime.now(timezone.utc),
            "sources": sources or [],
            "citations": citations or [],
            "active_context": active_context
        }

        await self.messages.replace_one(
            {"message_id": str(message_id)},
            document,
            upsert = True
        )

        return message_id, document["created_at"]

    async def get_recent_messages(
        self,
        session_id: UUID,
        context_id: UUID | None = None,
        limit: int = 10
    ) -> list[dict]:

        query = {
            "session_id": str(session_id)
        }

        if context_id is not None:
            query["context_id"] = str(context_id)

        cursor = (
            self.messages
            .find(query)
            .sort("created_at", DESCENDING)
            .limit(limit)
        )

        messages = await cursor.to_list(length = limit)

        return list(reversed(messages))

    
    ## === Create User ===
    async def create_user(
        self,
        user_id: UUID
    ) -> UserMemory:

        user_id = str(user_id)

        document = {
            "_id": user_id,
            "user_id": user_id,
            "created_at": datetime.now(timezone.utc),
            "metadata": {}
        }

        await self.users.insert_one(document)

        return UserMemory.model_validate(document)

    ## === Retrieve All Users ===
    async def get_users(self) -> list[UserMemory]:

        cursor = self.users.find().sort(
            "created_at",
            DESCENDING
        )

        documents = await cursor.to_list(length = None)

        return [
            UserMemory.model_validate(document)
            for document in documents
        ]

    ## === Retrieve User Sessions ===
    async def list_sessions(
        self,
        user_id: UUID,
        cursor: str | None = None,
        limit: int = 25
    ) -> tuple[list[Session], str | None, bool]:

        query = {
            "user_id": str(user_id)
        }

        if cursor is not None:
            query["session_id"] = {"$lt": cursor}

        sessions_cursor = (
            self.sessions
            .find(query)
            .sort("session_id", DESCENDING)
            .limit(limit + 1)
        )

        documents = await sessions_cursor.to_list(length = limit + 1)

        has_more = len(documents) > limit

        documents = documents[:limit]

        sessions = [
            Session.model_validate(document)
            for document in documents
        ]

        next_cursor = (
            str(sessions[-1].session_id)
            if has_more and sessions
            else None
        )

        return sessions, next_cursor, has_more

    ## === Retrieve Session Messages ===
    async def get_session_messages(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> list[dict]:

        cursor = (
            self.messages
            .find({
                "user_id": str(user_id),
                "session_id": str(session_id)
            })
            .sort("created_at", ASCENDING)
        )

        messages = await cursor.to_list(length = None)

        return messages