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
    """
    Creates a new user and returns the user details.
    """
    try:
        ## === Create User ===
        user = await request.app.state.user_service.create_user(
            nickname = payload.nickname
        )

    ## === Handle Duplicate User ===
    except DuplicateKeyError:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = "User already exists."
        )

    ## === Construct User Response ===
    return UserResponse(
        user_id = user.user_id,
        nickname = user.nickname,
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
    """
    Retrieves all registered users.
    """
    ## === Retrieve User Records ===
    return await request.app.state.user_service.get_users()