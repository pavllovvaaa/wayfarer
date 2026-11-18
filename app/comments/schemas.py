from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class CommentUpdate(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class CommentResponse(BaseModel):
    id: int
    text: str
    user_id: int
    trip_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)