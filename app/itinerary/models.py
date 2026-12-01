from datetime import date, time
from sqlalchemy import Integer, String, Date, Time, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    __table_args__ = (
        Index(
            "ix_itinerary_trip_date_time_order",
            "trip_id",
            "item_date",
            "start_time",
            "order"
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

    route_id: Mapped[int | None] = mapped_column(
        ForeignKey("trip_routes.id", ondelete="SET NULL"),
        nullable=True
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    item_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    start_time: Mapped[time | None] = mapped_column(
        Time,
        nullable=True
    )

    end_time: Mapped[time | None] = mapped_column(
        Time,
        nullable=True
    )

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    order: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )