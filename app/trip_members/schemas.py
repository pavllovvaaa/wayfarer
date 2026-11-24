from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict

class TripMemberCreate(BaseModel):
    user_id: int
    role: Literal["editor", "viewer"] = "viewer"

class TripMemberUpdate(BaseModel):
    role: Literal["editor", "viewer"]

class TripMemberResponse(BaseModel):
    id: int
    trip_id: int
    user_id: int
    role: str

    model_config = ConfigDict(from_attributes=True)

class TripInvitationResponse(BaseModel):
    id: int
    trip_id: int
    inviter_id: int
    invitee_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TripInvitationCreate(BaseModel):
    invitee_email: str


class TripInvitationAction(BaseModel):
    status: Literal["accepted", "declined"]
