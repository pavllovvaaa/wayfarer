from datetime import date
from fastapi import APIRouter, status, HTTPException, Depends, Query
from app.trips.schemas import TripCreate, TripUpdate, TripResponse
from app.trips import models
from app.core.database import get_db
from sqlalchemy.orm import Session
from app.users.dependencies import get_current_user
from app.users.models import User
from typing import Literal
from sqlalchemy import or_

router = APIRouter(
    prefix="/trips",
    tags=["Trips"]
)

@router.get("/", response_model=list[TripResponse])
def get_trips(
        destination: str | None=None,
        search: str | None=None,
        start_date_from: date | None= None,
        start_date_to: date | None = None,
        sort_by: Literal["start_date", "destination", "title"] = "start_date",
        sort_order: Literal["asc", "desc"] = "asc",
        limit: int = Query(default=10, ge=1, le=100),
        skip: int = Query(default=0, ge=0),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)):

    if start_date_from and start_date_to and start_date_from > start_date_to:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Start date cannot be later than end date"
        )

    query = db.query(models.Trip).filter(models.Trip.user_id == current_user.id)

    if destination:
        query=query.filter(models.Trip.destination == destination)
    if search:
        search_pattern=f'%{search}%'

        query = query.filter(
            or_(
                models.Trip.title.ilike(search_pattern),
                models.Trip.destination.ilike(search_pattern),
                models.Trip.description.ilike(search_pattern)
            ))
    if start_date_from:
        query=query.filter(models.Trip.start_date >= start_date_from)
    if start_date_to:
        query=query.filter(models.Trip.start_date <= start_date_to)

    sort_columns={
        'start_date': models.Trip.start_date,
        'destination': models.Trip.destination,
        'title': models.Trip.title
    }

    sort_column=sort_columns[sort_by]

    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    return query.offset(skip).limit(limit).all()

@router.post("/", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def create_trip(trip_data: TripCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_trip = models.Trip(**trip_data.model_dump(), user_id=current_user.id)
    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)
    return new_trip

@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    trip= db.query(models.Trip).filter(models.Trip.id == trip_id, models.Trip.user_id == current_user.id).first()
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return trip

@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(trip_id: int, trip_data: TripCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    trip= db.query(models.Trip).filter(models.Trip.id == trip_id, models.Trip.user_id == current_user.id).first()
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    for key, value in trip_data.model_dump().items():
        setattr(trip, key, value)
    db.commit()
    db.refresh(trip)
    return trip

@router.patch("/{trip_id}", response_model=TripResponse)
def patch_trip(
        trip_id: int,
        trip_data: TripUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    trip = db.query(models.Trip).filter(
        models.Trip.id == trip_id,
        models.Trip.user_id == current_user.id
    ).first()

    if trip is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )

    update_data = trip_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one field must be provided"
        )

    for field in ("title", "destination", "start_date", "end_date"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null"
            )

    new_start_date = update_data.get("start_date", trip.start_date)
    new_end_date = update_data.get("end_date", trip.end_date)

    if new_end_date < new_start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date cannot be earlier than start date"
        )

    for key, value in update_data.items():
        setattr(trip, key, value)

    db.commit()
    db.refresh(trip)

    return trip

@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    trip=  db.query(models.Trip).filter(models.Trip.id == trip_id, models.Trip.user_id == current_user.id).first()
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    db.delete(trip)
    db.commit()
    return None
