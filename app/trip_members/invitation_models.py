from datetime import datetime, timezone
from sqlalchemy import Integer, String, ForeignKey, DateTime, CheckConstraint, Index, text
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class TripInvitation(Base):
    __tablename__ = "trip_invitations"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'accepted', 'declined')",
            name="check_trip_invitation_status"
        ),
        Index(
            "uq_pending_trip_invitation",
            "trip_id",
            "invitee_id",
            unique=True,
            postgresql_where=text("status = 'pending'")
        ),
        Index(
            "ix_trip_invitations_invitee_id",
            "invitee_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"),
        nullable=False
    )

    inviter_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    invitee_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )