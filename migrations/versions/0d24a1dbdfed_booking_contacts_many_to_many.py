"""booking contacts many-to-many

Revision ID: 0d24a1dbdfed
Revises: a4c9f2d8e001
Create Date: 2026-12-17 20:07:21.865057

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0d24a1dbdfed'
down_revision: Union[str, None] = 'a4c9f2d8e001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'booking_series_contacts',
        sa.Column('booking_series_id', sa.Integer(), nullable=False),
        sa.Column('contact_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['booking_series_id'], ['booking_series.id']),
        sa.ForeignKeyConstraint(['contact_id'], ['contacts.id']),
        sa.PrimaryKeyConstraint('booking_series_id', 'contact_id'),
    )
    op.create_table(
        'booking_contacts',
        sa.Column('booking_id', sa.Integer(), nullable=False),
        sa.Column('contact_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['booking_id'], ['bookings.id']),
        sa.ForeignKeyConstraint(['contact_id'], ['contacts.id']),
        sa.PrimaryKeyConstraint('booking_id', 'contact_id'),
    )

    # SQLite can't drop a column that participates in a FK via ALTER TABLE;
    # recreate the tables without the column using batch mode.
    with op.batch_alter_table('booking_series') as batch_op:
        batch_op.drop_column('contact_id')
    with op.batch_alter_table('bookings') as batch_op:
        batch_op.drop_column('contact_id')


def downgrade() -> None:
    with op.batch_alter_table('bookings') as batch_op:
        batch_op.add_column(sa.Column('contact_id', sa.Integer(), nullable=True))
    with op.batch_alter_table('booking_series') as batch_op:
        batch_op.add_column(sa.Column('contact_id', sa.Integer(), nullable=True))
    op.drop_table('booking_contacts')
    op.drop_table('booking_series_contacts')
