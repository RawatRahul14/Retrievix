# === Modules ===
from fastapi import APIRouter, Request, status, HTTPException
from pymongo.errors import DuplicateKeyError

from retrievix.api.schemas.user import UserCreateRequest, UserResponse


# === Router Setup ===
router = APIRouter(
    prefix = "/users",
    tags = ["Users"]
)

# === Create User ===
@router.post(
    "",
    response_model = UserResponse,
    status_code = status.HTTP_201_CREATED
)
async def create_user(
    request: Request,
    payload: UserCreateRequest
) -> UserResponse:

    try:
        user = await request.app.state.user_service.create_user(
            user_id = payload.user_id
        )

    except DuplicateKeyError:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = "User already exists."
        )

    return UserResponse(
        user_id = user.user_id,
        created_at = user.created_at,
        session_count = 0
    )

# === Retrieve Users ===
@router.get(
    "",
    response_model = list[UserResponse]
)
async def get_users(
    request: Request
) -> list[UserResponse]:

    return await request.app.state.user_service.get_users()