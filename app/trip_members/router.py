from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.trip_members.models import TripMember
from app.trip_members.schemas import TripMemberCreate, TripMemberUpdate, TripMemberResponse

router = APIRouter(
    prefix="/trips/{trip_id}/members",
    tags=["Trip Members"]
)

def get_owned_trip(
    trip_id: int,
    current_user: User,
    db: Session
):
    trip = db.query(Trip).filter(
        Trip.id == trip_id,
        Trip.user_id == current_user.id
    ).first()

    if trip is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )

    return trip

@router.post(
    "/",
    response_model=TripMemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_member(
    trip_id: int,
    member_data: TripMemberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    user = db.query(User).filter(
        User.id == member_data.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if member_data.user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Owner cannot be added as a member"
        )

    existing_member = db.query(TripMember).filter(
        TripMember.trip_id == trip_id,
        TripMember.user_id == member_data.user_id
    ).first()

    if existing_member is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member"
        )

    member = TripMember(
        trip_id=trip_id,
        user_id=member_data.user_id,
        role=member_data.role
    )

    db.add(member)
    db.commit()
    db.refresh(member)

    return member

@router.get(
    "/",
    response_model=list[TripMemberResponse]
)
def get_members(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    return db.query(TripMember).filter(
        TripMember.trip_id == trip_id
    ).all()

@router.patch(
    "/{member_id}",
    response_model=TripMemberResponse
)
def update_member(
    trip_id: int,
    member_id: int,
    member_data: TripMemberUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    member = db.query(TripMember).filter(
        TripMember.id == member_id,
        TripMember.trip_id == trip_id
    ).first()

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    member.role = member_data.role

    db.commit()
    db.refresh(member)

    return member

@router.delete(
    "/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_member(
    trip_id: int,
    member_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    member = db.query(TripMember).filter(
        TripMember.id == member_id,
        TripMember.trip_id == trip_id
    ).first()

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    db.delete(member)
    db.commit()
