"""Primera migración: la base de datos trabaja en UTC.

Las marcas de tiempo técnicas se guardan en UTC y las fechas de negocio se resuelven en
Europe/Madrid (§4.3). Las tablas llegan con sus etapas: telegram_updates y partners en
la 2, proposals en la 5, daily_summary_runs en la 7.

Revisión: 0001
Anterior:
Fecha: 2026-12-05
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "DO $$ BEGIN "
        "EXECUTE format('ALTER DATABASE %I SET timezone TO ''UTC''', current_database()); "
        "END $$"
    )


def downgrade() -> None:
    op.execute(
        "DO $$ BEGIN EXECUTE format('ALTER DATABASE %I RESET timezone', current_database()); END $$"
    )
