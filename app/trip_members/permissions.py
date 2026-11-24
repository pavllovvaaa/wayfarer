from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.trips.models import Trip
from app.users.models import User
from app.trip_members.models import TripMember

def get_trip_role(
    trip_id: int,
    current_user: User,
    db: Session
) -> str:
    trip = db.query(Trip).filter(Trip.id == trip_id).first()

    if trip is None:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    if trip.user_id == current_user.id:
        return "owner"

    member = db.query(TripMember).filter(
        TripMember.trip_id == trip_id,
        TripMember.user_id == current_user.id
    ).first()

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    return member.role

def check_trip_access(
    trip_id: int,
    current_user: User,
    db: Session,
    allowed_roles: tuple[str, ...]
) -> Trip:
    trip = db.query(Trip).filter(Trip.id == trip_id).first()

    if trip is None:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    role = get_trip_role(trip_id, current_user, db)

    if role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    return trip
