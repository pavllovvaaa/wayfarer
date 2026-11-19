from datetime import date
from sqlalchemy import Integer, String, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class TripRoute(Base):
    __tablename__ = 'trip_routes'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    trip_id: Mapped[int] = mapped_column(
        ForeignKey('trips.id', ondelete='CASCADE'),
        nullable=False
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    order: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    arrival_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    departure_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
