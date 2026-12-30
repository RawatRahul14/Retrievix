# === Modules ===
from uuid import UUID, uuid4

from retrievix.agent.memory.repository import MemoryRepository
from retrievix.api.schemas.message import (
    MessageResponse,
    SessionMessagesResponse
)


# === Message Service ===
class MessageService:

    def __init__(self, repository: MemoryRepository, graph):
        self.repository = repository
        self.graph = graph

    ## === Initialize Agent State ===
    async def _initialize_agent_state(
        self,
        user_id: UUID,
        session_id: UUID,
        query: str,
        message_id: UUID
    ) -> dict:

        ## === Retrieve Session ===
        session = await self.repository.get_session(
            user_id = user_id,
            session_id = session_id
        )

        if session is None:
            raise ValueError("Session not found.")

        ## === Retrieve Contexts ===
        contexts = await self.repository.get_contexts(
            user_id = user_id,
            session_id = session_id
        )

        ## === Retrieve Active Context ===
        active_context = next(
            (
                context for context in contexts
                if context.context_id == session.active_context_id
            ),
            None
        )

        ## === Retrieve Recent Messages ===
        recent_messages = await self.repository.get_recent_messages(
            session_id = session_id,
            context_id = session.active_context_id
        )

        ## === Initialize Agent State ===
        return {
            "user_id": user_id,
            "document_ids": await self.repository.get_user_document_ids(user_id),
            "session_id": session_id,
            "message_id": message_id,
            "active_context_id": session.active_context_id,
            "active_context": active_context,
            "session": session,
            "available_contexts": contexts,
            "recent_context_ids": list(reversed(session.context_ids[-5:])),
            "recent_messages": recent_messages,
            "query": query
        }

    ## === Execute Agent ===
    async def execute_agent(
        self,
        user_id: UUID,
        session_id: UUID,
        query: str,
        message_id: UUID
    ) -> dict:

        ## === Initialize State ===
        initial_state = await self._initialize_agent_state(
            user_id = user_id,
            session_id = session_id,
            query = query,
            message_id = message_id
        )

        ## === Configure Checkpointing ===
        config = {
            "configurable": {
                "thread_id": str(session_id)
            }
        }

        ## === Invoke Agent Graph ===
        result = await self.graph.ainvoke(
            initial_state,
            config = config
        )

        ## === Persist Session ===
        session = result.get("session")

        if session is not None:
            await self.repository.save_session(session)

        ## === Persist Contexts ===
        for context in result.get("available_contexts", []):
            await self.repository.save_context(context)

        ## === Return Result ===
        return {
            "answer": result.get("answer", ""),
            "sources": result.get("sources", []),
            "citations": result.get("citations", []),
            "active_context": (
                result["active_context"].model_dump(mode = "json")
                if result.get("active_context")
                else None
            )
        }

    ## === Send Message ===
    async def send_message(
        self,
        user_id: UUID,
        session_id: UUID,
        content: str,
        query: str
    ) -> dict:

        ## === Validate Session ===
        session = await self.repository.get_session(
            user_id = user_id,
            session_id = session_id
        )

        if session is None:
            raise ValueError("Session not found.")

        ## === Generate Message ID ===
        message_id = uuid4()

        ## === Execute Agent ===
        result = await self.execute_agent(
            user_id = user_id,
            session_id = session_id,
            query = query,
            message_id = message_id
        )

        ## === Retrieve Active Context ===
        active_context = result.get("active_context")

        if active_context is None:
            raise ValueError("Agent did not produce an active context.")

        context_id = UUID(str(active_context["context_id"]))

        ## === Persist User Message ===
        user_message_id, user_created_at = await self.repository.save_message(
            user_id = user_id,
            session_id = session_id,
            context_id = context_id,
            role = "user",
            content = content,
            message_id = message_id
        )

        sources = [
            source.model_dump(mode = "json")
            for source in result["sources"]
        ]

        ## === Persist Assistant Message ===
        assistant_message_id, assistant_created_at = await self.repository.save_message(
            user_id = user_id,
            session_id = session_id,
            context_id = context_id,
            role = "assistant",
            content = result["answer"],
            sources = sources,
            citations = result["citations"],
            active_context = active_context
        )

        ## === Build Assistant Response ===
        assistant_message = MessageResponse(
            id = assistant_message_id,
            session_id = session_id,
            role = "assistant",
            content = result["answer"],
            created_at = assistant_created_at,
            sources = sources,
            citations = result["citations"],
            active_context = active_context
        )

        return {
            "assistant_message": assistant_message
        }

    ## === Retrieve Session Messages ===
    async def get_session_messages(
        self,
        user_id: UUID,
        session_id: UUID
    ) -> SessionMessagesResponse:

        ## === Validate Session ===
        session = await self.repository.get_session(
            user_id = user_id,
            session_id = session_id
        )

        if session is None:
            raise ValueError("Session not found.")

        ## === Retrieve Messages ===
        documents = await self.repository.get_session_messages(
            user_id = user_id,
            session_id = session_id
        )

        ## === Format Messages ===
        messages = [
            MessageResponse(
                id = document["message_id"],
                session_id = document["session_id"],
                role = document["role"],
                content = document["content"],
                created_at = document.get("created_at"),
                sources = document.get("sources", []),
                citations = document.get("citations", []),
                active_context = document.get("active_context")
            )
            for document in documents
        ]

        return SessionMessagesResponse(messages = messages)