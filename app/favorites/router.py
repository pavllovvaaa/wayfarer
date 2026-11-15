from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.favorites.models import Favorite
from app.favorites.schemas import FavoriteResponse
from app.trips.schemas import TripResponse
from fastapi import APIRouter, Depends, HTTPException, status, Response

router = APIRouter(
    prefix="/favorites",
    tags=["Favorites"]
)

@router.post(
    "/{trip_id}",
    response_model=FavoriteResponse,
    status_code=status.HTTP_201_CREATED
)
def add_favorite(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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

    existing_favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.trip_id == trip_id
    ).first()

    if existing_favorite:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Trip is already in favorites"
        )

    new_favorite = Favorite(
        user_id=current_user.id,
        trip_id=trip_id
    )

    db.add(new_favorite)
    db.commit()
    db.refresh(new_favorite)

    return new_favorite

@router.get(
    "/",
    response_model=list[TripResponse]
)
def get_favorites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    favorites = db.query(Trip).join(
        Favorite,
        Favorite.trip_id == Trip.id
    ).filter(
        Favorite.user_id == current_user.id
    ).all()

    return favorites

@router.delete(
    "/{trip_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_favorite(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    favorite = db.query(Favorite).filter(
        Favorite.trip_id == trip_id,
        Favorite.user_id == current_user.id
    ).first()

    if favorite is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Favorite not found"
        )

    db.delete(favorite)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
