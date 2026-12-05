# === Modules ===
from fastapi import APIRouter

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger


# === Router Setup ===
router = APIRouter()

settings = get_settings()
logger = get_logger(__name__)

# === Health Check ===
@router.get("/health", tags = ["Health"])
async def health_check() -> dict[str, str]:
    """
    Check whether the API is running.
    """

    logger.info("Health check requested")

    return {
        "status": "healthy",
        "application": settings.app_name,
    }