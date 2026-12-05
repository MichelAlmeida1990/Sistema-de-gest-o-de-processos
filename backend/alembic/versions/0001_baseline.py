"""Baseline do schema — estado atual dos modelos em main (2f7b7ee).

Cria exatamente as tabelas que o antigo Base.metadata.create_all()
criava no boot (o boot não cria mais tabelas — ver main.py).
Migrações futuras usam op.create_table/op.add_column etc.

ATENÇÃO: as tabelas do funil não estão neste metadata (o modelo de
funil não é importado em app.models) — elas continuam sendo criadas
por backend/create_funnel_tables.py, como antes.
"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    from app.core.base import Base
    import app.models  # noqa: F401  (registra os modelos no metadata)

    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    from app.core.base import Base
    import app.models  # noqa: F401

    Base.metadata.drop_all(bind=op.get_bind())
