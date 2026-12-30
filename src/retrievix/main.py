# === Modules ===
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import AsyncMongoClient

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger, setup_logging

from retrievix.api.routes.v1.health import router as health_router
from retrievix.api.routes.v1.session import router as session_router
from retrievix.api.services.session import SessionService
from retrievix.api.routes.v1.user import router as user_router
from retrievix.api.services.user import UserService
from retrievix.api.services.message import MessageService
from retrievix.api.routes.v1.message import router as message_router
from retrievix.api.routes.v1.document import router as document_router
from retrievix.api.services.document import DocumentService

from retrievix.agent.memory.repository import MemoryRepository

from retrievix.core.database import connect_database, disconnect_database

from retrievix.agent.graph import initialize_graph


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

    ## === Establishing the PostgreSQL Connection ===
    await connect_database()

    ## === Establishing the MongoDB Connection ===
    mongo_client = AsyncMongoClient(settings.mongodb_url)
    mongo_database = mongo_client[settings.mongodb_database]

    memory_repository = MemoryRepository(mongo_database)
    await memory_repository.initialize_indexes()
    ## === Initializing Agent Graph ===
    graph = await initialize_graph(mongo_client)

    ## === Initializing Application Services ===
    app.state.mongo_client = mongo_client
    app.state.memory_repository = memory_repository
    app.state.user_service = UserService(memory_repository)
    app.state.session_service = SessionService(memory_repository)
    app.state.message_service = MessageService(memory_repository, graph)
    app.state.document_service = DocumentService(memory_repository)
    app.state.graph = graph

    yield

    ## === Terminating Database Connections ===
    await mongo_client.close()
    await disconnect_database()

    ## === Application Shutting Down ===
    logger.info(f"Stopping {settings.app_name}...")


# === FastAPI Application ===
app = FastAPI(
    title = settings.app_name,
    version = settings.app_version,
    debug = settings.debug,
    lifespan = lifespan
)

# === CORS Configuration ===
app.add_middleware(
    CORSMiddleware,
    allow_origins = [
        "http://localhost:5173",
    ],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"]
)

# === Register API Routers ===
app.include_router(health_router)

app.include_router(
    session_router,
    prefix = "/api/v1"
)
app.include_router(
    user_router,
    prefix = "/api/v1"
)
app.include_router(
    message_router,
    prefix = "/api/v1"
)
app.include_router(document_router, prefix = "/api/v1")