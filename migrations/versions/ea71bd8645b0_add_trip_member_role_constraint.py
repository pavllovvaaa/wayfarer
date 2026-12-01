"""add trip member role constraint

Revision ID: ea71bd8645b0
Revises: f918da2d4660
Create Date: 2026-12-01 16:12:09.951897

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ea71bd8645b0'
down_revision: Union[str, Sequence[str], None] = 'f918da2d4660'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_trip_member_role",
        "trip_members",
        "role IN ('owner', 'editor', 'viewer')"
    )

def downgrade() -> None:
    op.drop_constraint(
        "check_trip_member_role",
        "trip_members",
        type_="check"
    )
