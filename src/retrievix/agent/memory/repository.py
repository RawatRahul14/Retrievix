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
        self.user_documents = database["user_documents"]

    # === Index Initialization ===
    async def initialize_indexes(self):

        ## === User Document Index ===
        await self.user_documents.create_index(
            [("user_id", ASCENDING), ("document_id", ASCENDING)],
            unique = True
        )

        ## === User and Session Indexes ===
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

        ## === Context Indexes ===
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

        ## === Message Indexes ===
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

    # === User Operations ===
    async def user_exists(
            self,
            user_id: UUID
    ) -> bool:
        """
        Checks whether a user exists in the database.
        """
        ## === User Existence Check ===
        return await self.users.find_one(
            {"user_id": str(user_id)}, {"_id": 1}
        ) is not None

    async def link_document(
            self,
            user_id: UUID,
            document_id: int
    ) -> None:
        """
        Associates a document with a user.
        """
        ## === Document Association ===
        await self.user_documents.update_one(
            {"user_id": str(user_id), "document_id": document_id},
            {"$setOnInsert": {"created_at": datetime.now(timezone.utc)}},
            upsert = True
        )

    async def get_user_document_ids(
        self,
        user_id: UUID
    ) -> list[int]:
        """
        Retrieves all document IDs associated with a user.
        """
        ## === Retrieve Associated Document IDs ===
        cursor = self.user_documents.find(
            {"user_id": str(user_id)}, {"_id": 0, "document_id": 1}
        )
        return [item["document_id"] for item in await cursor.to_list(length = None)]

    async def get_or_create_user(
        self,
        user_id: UUID
    ) -> UserMemory:
        """
        Retrieves an existing user or creates a new user record.
        """
        user_id = str(user_id)

        ## === Create User If Not Found ===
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

        ## === Retrieve User Record ===
        document = await self.users.find_one(
            {"user_id": user_id}
        )

        return UserMemory.model_validate(document)

    # === Session Operations ===
    async def get_or_create_session(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> Session:
        """
        Retrieves an existing session or creates a new session for a user.
        """
        user_id = str(user_id)
        session_id = str(session_id)

        ## === Create Session If Not Found ===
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

        ## === Retrieve Session Record ===
        document = await self.sessions.find_one(
            {"session_id": session_id}
        )

        session = Session.model_validate(document)

        ## === Validate Session Ownership ===
        if session.user_id != UUID(user_id):
            raise ValueError("Session does not belong to this user.")

        return session

    async def get_session(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> Session | None:
        """
        Retrieves a session belonging to a specific user.
        """
        ## === Retrieve Session Record ===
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
        """
        Saves a session to the database.
        """
        ## === Serialize Session ===
        document = session.model_dump(mode = "json")
        document["_id"] = str(session.session_id)

        ## === Persist Session ===
        await self.sessions.replace_one(
            {"session_id": str(session.session_id)},
            document,
            upsert = True
        )

    # === Context Operations ===
    async def get_contexts(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> list[ContextNode]:
        """
        Retrieves all context nodes associated with a user and session.
        """
        ## === Retrieve Session Contexts ===
        cursor = self.contexts.find({
            "user_id": str(user_id),
            "session_id": str(session_id)
        })

        documents = await cursor.to_list(length = None)

        ## === Validate Context Records ===
        return [
            ContextNode.model_validate(document)
            for document in documents
        ]

    async def save_context(
        self,
        context: ContextNode
    ) -> None:
        """
        Saves a context node to the database.
        """
        ## === Serialize Context ===
        document = context.model_dump(mode = "json")
        document["_id"] = str(context.context_id)

        ## === Persist Context ===
        await self.contexts.replace_one(
            {"context_id": str(context.context_id)},
            document,
            upsert = True
        )

    # === Message Operations ===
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
        """
        Saves a message and its associated metadata to the database.
        """
        ## === Generate Message ID ===
        message_id = message_id or uuid4()

        ## === Construct Message Document ===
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

        ## === Persist Message ===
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
        """
        Retrieves the most recent messages from a session or context.
        Returns messages in chronological order.
        """
        ## === Construct Message Query ===
        query = {
            "session_id": str(session_id)
        }

        if context_id is not None:
            query["context_id"] = str(context_id)

        ## === Retrieve Recent Messages ===
        cursor = (
            self.messages
            .find(query)
            .sort("created_at", DESCENDING)
            .limit(limit)
        )

        messages = await cursor.to_list(length = limit)

        ## === Restore Chronological Order ===
        return list(reversed(messages))

    # === User Creation and Retrieval ===
    async def create_user(
        self,
        user_id: UUID,
        nickname: str | None = None
    ) -> UserMemory:
        """
        Creates a new user record in the database.
        """
        user_id = str(user_id)

        ## === Construct User Document ===
        document = {
            "_id": user_id,
            "user_id": user_id,
            "nickname": nickname,
            "created_at": datetime.now(timezone.utc),
            "metadata": {}
        }

        ## === Insert User Record ===
        await self.users.insert_one(document)

        return UserMemory.model_validate(document)

    async def get_users(self) -> list[UserMemory]:
        """
        Retrieves all users, ordered by creation date.
        """
        ## === Retrieve Users By Creation Date ===
        cursor = self.users.find().sort(
            "created_at",
            DESCENDING
        )

        documents = await cursor.to_list(length = None)

        ## === Validate User Records ===
        return [
            UserMemory.model_validate(document)
            for document in documents
        ]

    # === Session Retrieval ===
    async def list_sessions(
        self,
        user_id: UUID,
        cursor: str | None = None,
        limit: int = 25
    ) -> tuple[list[Session], str | None, bool]:
        """
        Retrieves a paginated list of sessions belonging to a user.
        Returns the sessions, the next pagination cursor, and whether more
        sessions are available.
        """
        ## === Construct Session Query ===
        query = {
            "user_id": str(user_id)
        }

        ## === Apply Pagination Cursor ===
        if cursor is not None:
            query["session_id"] = {"$lt": cursor}

        ## === Retrieve Sessions ===
        sessions_cursor = (
            self.sessions
            .find(query)
            .sort("session_id", DESCENDING)
            .limit(limit + 1)
        )

        documents = await sessions_cursor.to_list(length = limit + 1)

        ## === Determine Pagination State ===
        has_more = len(documents) > limit

        documents = documents[:limit]

        ## === Validate Session Records ===
        sessions = [
            Session.model_validate(document)
            for document in documents
        ]

        ## === Generate Next Pagination Cursor ===
        next_cursor = (
            str(sessions[-1].session_id)
            if has_more and sessions
            else None
        )

        return sessions, next_cursor, has_more

    async def get_session_messages(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> list[dict]:
        """
        Retrieves all messages belonging to a specific user and session,
        ordered chronologically.
        """
        ## === Retrieve Session Messages ===
        cursor = (
            self.messages
            .find({
                "user_id": str(user_id),
                "session_id": str(session_id)
            })
            .sort("created_at", ASCENDING)
        )

        return await cursor.to_list(length = None)