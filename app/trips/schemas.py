from datetime import date
from pydantic import BaseModel, Field

class TripCreate(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    destination: str = Field(min_length=2, max_length=100)
    start_date: date
    end_date: date
    description: str | None = None

class TripResponse(BaseModel):
    id: int
    title: str
    destination: str
    start_date: date
    end_date: date
    description: str | None = None
