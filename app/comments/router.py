
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.comments.models import Comment
from app.comments.schemas import (
    CommentCreate,
    CommentUpdate,
    CommentResponse,
)

router = APIRouter(
    prefix="/comments",
    tags=["Comments"]
)

@router.post(
    "/{trip_id}",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_comment(
    trip_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()

    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )

    comment = Comment(
        text=comment_data.text,
        user_id=current_user.id,
        trip_id=trip_id
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment