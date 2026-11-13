from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '078312039d6b'
down_revision: Union[str, Sequence[str], None] = 'bd5be23b751e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column(
       'trips',
        sa.Column('user_id', sa.Integer(), nullable=True),
    )
    op.execute('UPDATE trips SET user_id=1 WHERE user_id is NULL')
    op.alter_column(
        'trips',
        'user_id',
        existing_type=sa.Integer(),
        nullable=False
    )
    op.create_foreign_key(
        'fk_trips_user_id_users',
        'trips',
        'users',
        ['user_id'],
        ['id'],
    )

def downgrade() -> None:
    op.drop_constraint(
        'fk_trips_user_id_trips',
        'trips',
        type_='foreignkey'
    )
    op.drop_column('trips', 'user_id')