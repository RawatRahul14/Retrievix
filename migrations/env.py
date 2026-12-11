# === Modules ===
from logging.config import fileConfig

from sqlalchemy import create_engine, pool

from alembic import context

from retrievix.core.config import get_settings
from retrievix.database.base import Base
from retrievix.database.models import Document, Chunk


# === Alembic Configuration ===
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# === Database Configuration ===
settings = get_settings()

database_url = settings.postgres_url.replace(
    "postgresql://",
    "postgresql+psycopg://",
    1
)

target_metadata = Base.metadata

# === Offline Migrations ===
def run_migrations_offline() -> None:
    context.configure(
        url = database_url,
        target_metadata = target_metadata,
        literal_binds = True,
        dialect_opts = {"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

# === Online Migrations ===
def run_migrations_online() -> None:
    connectable = create_engine(
        database_url,
        poolclass = pool.NullPool
    )

    with connectable.connect() as connection:
        context.configure(
            connection = connection,
            target_metadata = target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()

# === Migration Execution ===
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()