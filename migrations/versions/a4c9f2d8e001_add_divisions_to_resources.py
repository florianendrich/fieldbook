"""add divisions to resources

Revision ID: a4c9f2d8e001
Revises: f3b70fca2005
Create Date: 2026-12-17 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a4c9f2d8e001'
down_revision: Union[str, None] = 'f3b70fca2005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'resources',
        sa.Column('divisions', sa.String(), nullable=False, server_default='quarters'),
    )


def downgrade() -> None:
    op.drop_column('resources', 'divisions')
