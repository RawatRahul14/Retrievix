# === Modules ===
from psycopg_pool import AsyncConnectionPool

from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger

from pgvector.psycopg import register_vector_async


# === Database Configuration ===
settings = get_settings()

logger = get_logger(__name__)

# === Connection Configuration ===
async def configure_connection(connection) -> None:
    await register_vector_async(connection)

# === Connecion Pool ===
pool = AsyncConnectionPool(
    conninfo = settings.postgres_url,
    min_size = 2,
    max_size = 10,
    configure = configure_connection,
    open = False
)

# === Database Life cycle ===
async def connect_database() -> None:
    """
    Open the PostgreSQL connection Pool
    """

    await pool.open()

    ## === Waiting until one connection is formed ===
    await pool.wait()

    logger.info("Postgres connection is established.")

async def disconnect_database() -> None:
    """
    Closes the PostgreSQL connection Pool
    """
    await pool.close()

    logger.info("Postgres connection is closed.")

# === DataBase Health ===
async def check_database_health() -> bool:
    """
    Checks if the connection is healthy or not.
    """
    async with pool.connection() as connection:
        await connection.execute("SELECT 1")

    return True