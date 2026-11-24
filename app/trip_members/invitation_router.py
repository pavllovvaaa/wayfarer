from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.trip_members.models import TripMember
from app.trip_members.invitation_models import TripInvitation
from app.trip_members.schemas import TripInvitationCreate, TripInvitationResponse

router = APIRouter(
    tags=["Trip Invitations"]
)

@router.post(
    "/trips/{trip_id}/invitations/",
    response_model=TripInvitationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_invitation(
    trip_id: int,
    invitation_data: TripInvitationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    trip = db.query(Trip).filter(
        Trip.id == trip_id,
        Trip.user_id == current_user.id
    ).first()

    if trip is None:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    invitee = db.query(User).filter(
        User.email == invitation_data.invitee_email
    ).first()

    if invitee is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if invitee.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Cannot invite yourself"
        )

    existing_member = db.query(TripMember).filter(
        TripMember.trip_id == trip_id,
        TripMember.user_id == invitee.id
    ).first()

    if existing_member is not None:
        raise HTTPException(
            status_code=400,
            detail="User is already a member"
        )

    existing_invitation = db.query(TripInvitation).filter(
        TripInvitation.trip_id == trip_id,
        TripInvitation.invitee_id == invitee.id,
        TripInvitation.status == "pending"
    ).first()

    if existing_invitation is not None:
        raise HTTPException(
            status_code=400,
            detail="Invitation already exists"
        )

    invitation = TripInvitation(
        trip_id=trip_id,
        inviter_id=current_user.id,
        invitee_id=invitee.id
    )

    db.add(invitation)
    db.commit()
    db.refresh(invitation)

    return invitation

@router.get(
    "/invitations/",
    response_model=list[TripInvitationResponse]
)
def get_invitations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(TripInvitation).filter(
        TripInvitation.invitee_id == current_user.id
    ).all()

@router.post(
    "/invitations/{invitation_id}/accept",
    response_model=TripInvitationResponse
)
def accept_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    invitation = db.query(TripInvitation).filter(
        TripInvitation.id == invitation_id,
        TripInvitation.invitee_id == current_user.id
    ).first()

    if invitation is None:
        raise HTTPException(
            status_code=404,
            detail="Invitation not found"
        )

    if invitation.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Invitation is not pending"
        )

    member = TripMember(
        trip_id=invitation.trip_id,
        user_id=current_user.id,
        role="viewer"
    )

    db.add(member)
    invitation.status = "accepted"

    db.commit()
    db.refresh(invitation)

    return invitation

@router.post(
    "/invitations/{invitation_id}/decline",
    response_model=TripInvitationResponse
)
def decline_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    invitation = db.query(TripInvitation).filter(
        TripInvitation.id == invitation_id,
        TripInvitation.invitee_id == current_user.id
    ).first()

    if invitation is None:
        raise HTTPException(
            status_code=404,
            detail="Invitation not found"
        )

    if invitation.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Invitation is not pending"
        )

    invitation.status = "declined"

    db.commit()
    db.refresh(invitation)

    return invitation