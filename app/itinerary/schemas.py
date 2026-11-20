from datetime import date, time
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class ItineraryItemCreate(BaseModel):
    route_id: int | None = None

    title: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=2000)

    item_date: date

    start_time: time | None = None
    end_time: time | None = None

    category: Literal[
        "attraction",
        "activity",
        "restaurant",
        "other"
    ]

    order: int = Field(ge=1)

    @model_validator(mode="after")
    def validate_times(self):
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError(
                "End time must be later than start time"
            )

        return self

class ItineraryItemUpdate(BaseModel):
    route_id: int | None = None

    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=2000)

    item_date: date | None = None

    start_time: time | None = None
    end_time: time | None = None

    category: Literal[
        "attraction",
        "activity",
        "restaurant",
        "other"
    ] | None = None

    order: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_times(self):
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError(
                "End time must be later than start time"
            )

        return self

class ItineraryItemResponse(BaseModel):
    id: int
    trip_id: int
    route_id: int | None

    title: str
    description: str | None

    item_date: date

    start_time: time | None
    end_time: time | None

    category: str
    order: int

    model_config = ConfigDict(from_attributes=True)