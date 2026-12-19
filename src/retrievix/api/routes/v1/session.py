# === Modules ===
from uuid import UUID

from fastapi import APIRouter, Request, status, HTTPException

from retrievix.api.schemas.session import SessionCreateRequest, SessionResponse


# === Router Setup ===
router = APIRouter(
    prefix = "/sessions",
    tags = ["Sessions"]
)


# === Create Session ===
@router.post(
    "",
    response_model = SessionResponse,
    status_code = status.HTTP_201_CREATED
)
async def create_session(
    request: Request,
    payload: SessionCreateRequest
) -> SessionResponse:

    session = await request.app.state.session_service.create_session(
        user_id = payload.user_id,
        metadata = payload.metadata
    )

    return SessionResponse.model_validate(session.model_dump())

# === Retrieve Session ===
@router.get(
    "/{session_id}",
    response_model = SessionResponse
)
async def get_session(
    session_id: UUID,
    user_id: UUID,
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

    return SessionResponse.model_validate(session.model_dump())