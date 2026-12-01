from datetime import date
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.trips.route_models import TripRoute
from app.itinerary.models import ItineraryItem
from app.budget.models import Expense
from sqlalchemy import String, Integer, Text, Date, ForeignKey, Index

class Trip(Base):
    __tablename__ = 'trips'

    __table_args__ = (
        Index("ix_trips_user_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey('users.id'),
        nullable=False
    )
    title: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    destination: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
