from datetime import date
from pydantic import BaseModel, Field, ConfigDict, model_validator

class TripCreate(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    destination: str = Field(min_length=2, max_length=100)
    start_date: date
    end_date: date
    description: str | None = None

    @model_validator(mode='after')
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError(
                'Дата окончания поездки не может быть раньше даты начала'
            )

        return self

class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    destination: str
    start_date: date
    end_date: date
    description: str | None = None