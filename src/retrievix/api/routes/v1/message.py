# === Modules ===
from uuid import UUID

from fastapi import APIRouter, Request, status, HTTPException

from retrievix.api.schemas.message import SessionMessagesResponse, MessageCreateRequest, MessageSendResponse


# === Router Setup ===
router = APIRouter(
    tags = ["Messages"]
)

# === Retrieve Session Messages ===
@router.get(
    "/users/{user_id}/sessions/{session_id}/messages",
    response_model = SessionMessagesResponse
)
async def get_session_messages(
    user_id: UUID,
    session_id: UUID,
    request: Request
) -> SessionMessagesResponse:
    """
    Retrieves all messages belonging to a specific session.
    """
    try:
        ## === Retrieve Session Messages ===
        return await request.app.state.message_service.get_session_messages(
            user_id = user_id,
            session_id = session_id
        )

    ## === Handle Missing Session ===
    except ValueError:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Session not found."
        )

# === Send Message ===
@router.post(
    "/users/{user_id}/sessions/{session_id}/messages",
    response_model = MessageSendResponse,
    status_code = status.HTTP_201_CREATED
)
async def send_message(
    user_id: UUID,
    session_id: UUID,
    payload: MessageCreateRequest,
    request: Request
) -> MessageSendResponse:
    """
    Processes and sends a message within a specific session.
    """
    try:
        ## === Process Message ===
        return await request.app.state.message_service.send_message(
            user_id = user_id,
            session_id = session_id,
            content = payload.content,
            query = payload.query
        )

    ## === Handle Missing Session or User ===
    except ValueError as error:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = str(error)
        )