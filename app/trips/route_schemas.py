from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator

class TripRouteCreate(BaseModel):
    city: str = Field(min_length=2, max_length=100)
    order: int = Field(ge=1)
    arrival_date: date
    departure_date: date

    @model_validator(mode='after')
    def validate_dates(self):
        if self.departure_date < self.arrival_date:
            raise ValueError(
                'Departure date cannot be earlier than arrival date'
            )

        return self

class TripRouteResponse(BaseModel):
    id: int
    trip_id: int
    city: str
    order: int
    arrival_date: date
    departure_date: date

    model_config = ConfigDict(from_attributes=True)
