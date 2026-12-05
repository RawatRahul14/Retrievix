# === Modules ===
from fastapi import APIRouter, status, HTTPException

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger

from retrievix.core.database import check_database_health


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

# === Readiness Check ===
@router.get("/ready", tags = ["Health"])
async def readiness_check() -> dict[str, str]:
    """
    Checks if the database connection is ready or not
    """
    try:

        await check_database_health()

        logger.info("Database connection is available.")

        return {
            "status": "ready",
            "database": "connected"
        }

    except Exception as e:

        logger.exception("Databae connection is not available.")

        raise HTTPException(
            status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
            DETAIL = {
                "status": "not ready",
                "database": "not connected"
            }
        )