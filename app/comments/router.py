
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

@router.get(
    "/{trip_id}",
    response_model=list[CommentResponse]
)
def get_comments(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()

    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )

    comments = (
        db.query(Comment)
        .filter(Comment.trip_id == trip_id)
        .order_by(Comment.created_at.asc())
        .all()
    )

    return comments

@router.put(
    "/{comment_id}",
    response_model=CommentResponse
)
def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    comment = (
        db.query(Comment)
        .filter(
            Comment.id == comment_id,
            Comment.user_id == current_user.id
        )
        .first()
    )

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    comment.text = comment_data.text

    db.commit()
    db.refresh(comment)

    return comment

@router.delete(
    "/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    comment = (
        db.query(Comment)
        .filter(
            Comment.id == comment_id,
            Comment.user_id == current_user.id
        )
        .first()
    )

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    db.delete(comment)
    db.commit()