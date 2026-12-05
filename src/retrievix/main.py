# === Modules ===
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger, setup_logging
from retrievix.api.routes.v1.health import router as health_router


# === Application Setup ===
settings = get_settings()
setup_logging()
logger = get_logger(__name__)

# === Application Lifecycle ===
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Handle Application Start and Shutdown
    """
    ## === Application Start ===
    logger.info(f"Starting {settings.app_name}...")

    yield

    ## === application Shutting Down ===
    logger.info(f"Stopping {settings.app_name}...")


# === Fast Api Application ===
app = FastAPI(
    title = settings.app_name,
    version = settings.app_version,
    debug = settings.debug,
    lifespan = lifespan
)

# === Registerd API routers ===
app.include_router(health_router)