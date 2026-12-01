"""add trip invitation status constraint

Revision ID: 32d8a7f6fc8d
Revises: ea71bd8645b0
Create Date: 2026-12-01 16:19:50.867031

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '32d8a7f6fc8d'
down_revision: Union[str, Sequence[str], None] = 'ea71bd8645b0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_trip_invitation_status",
        "trip_invitations",
        "status IN ('pending', 'accepted', 'declined')"
    )

def downgrade() -> None:
    op.drop_constraint(
        "check_trip_invitation_status",
        "trip_invitations",
        type_="check"
    )
