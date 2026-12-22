
# === Modules ===
from uuid import UUID

from fastapi import APIRouter, Request, status, HTTPException

from retrievix.api.schemas.session import SessionCreateRequest, SessionResponse


# === Router Setup ===
router = APIRouter(
    tags = ["Sessions"]
)


# === Create Session ===
@router.post(
    "/users/{user_id}/sessions",
    response_model = SessionResponse,
    status_code = status.HTTP_201_CREATED
)
async def create_session(
    user_id: UUID,
    request: Request,
    payload: SessionCreateRequest
) -> SessionResponse:

    session = await request.app.state.session_service.create_session(
        user_id = user_id,
        title = payload.title
    )

    session_data = session.model_dump()
    session_data["title"] = session.metadata.get("title")

    return SessionResponse.model_validate(session_data)

# === Retrieve Session ===
@router.get(
    "/users/{user_id}/sessions/{session_id}",
    response_model = SessionResponse
)
async def get_session(
    user_id: UUID,
    session_id: UUID,
    request: Request
) -> SessionResponse:

    session = await request.app.state.session_service.get_session(
        user_id = user_id,
        session_id = session_id
    )

    if session is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Session not found."
        )

    session_data = session.model_dump()
    session_data["title"] = session.metadata.get("title")

    return SessionResponse.model_validate(session_data)

# === Retrieve User Sessions ===
@router.get(
    "/users/{user_id}/sessions"
)
async def get_user_sessions(
    user_id: UUID,
    request: Request,
    cursor: str | None = None,
    limit: int = 25
) -> dict:

    return await request.app.state.session_service.list_sessions(
        user_id = user_id,
        cursor = cursor,
        limit = limit
    )