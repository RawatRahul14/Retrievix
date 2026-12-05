# === Modules ===
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger, setup_logging
from retrievix.api.routes.v1.health import router as health_router

from retrievix.core.database import connect_database, disconnect_database, check_database_health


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

    ## === Establishing the Cconnection to the Database ===
    await connect_database()

    yield

    ## === Terminating the connections to the database ===
    await disconnect_database()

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