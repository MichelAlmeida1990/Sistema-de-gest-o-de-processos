# Ambiente de migrações Alembic.
#
# A URL do banco vem de DATABASE_URL (via app.core.config), nunca
# deste arquivo. O metadata alvo é o Base.metadata do app, com
# todos os modelos importados — a baseline 0001 cria exatamente o
# schema que o antigo Base.metadata.create_all() criava no boot.
import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# backend/ precisa estar no path para `import app...` funcionar.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.base import Base  # noqa: E402
import app.models  # noqa: E402,F401  (registra todos os modelos)
from app.core.config import get_database_url  # noqa: E402

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Rodar migrações sem conexão com o banco."""
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Rodar migrações com conexão com o banco."""
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = get_database_url()
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
