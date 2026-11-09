from datetime import date
from sqlalchemy import String, Integer, Text, Date
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class Trip(Base):
    __tablename__ = 'trips'
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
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
        nullable=False
    )
