from fastapi import APIRouter, status, HTTPException, Depends
from app.trips.schemas import TripCreate, TripResponse
from app.trips import models
from app.core.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/trips",
    tags=["Trips"]
)

@router.get("/", response_model=list[TripResponse])
def get_trips(db: Session = Depends(get_db)):
    return db.query(models.Trip).all()

@router.post("/", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
async def create_trip(trip: TripCreate):
    global next_trip_id
    new_trip = TripResponse(id=next_trip_id, **trip.model_dump())
    trips.append(new_trip)
    next_trip_id += 1
    return new_trip

@router.get("/{trip_id}", response_model=TripResponse)
async def get_trip(trip_id: int):
    for trip in trips:
        if trip.id == trip_id:
            return trip
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")

@router.put("/{trip_id}", response_model=TripResponse)
async def update_trip(trip_id: int, trip_data: TripCreate):
    for index, trip in enumerate(trips):
        if trip.id == trip_id:
            updated_trip = TripResponse(id=trip_id, **trip_data.model_dump())
            trips[index] = updated_trip
            return updated_trip
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")

@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip(trip_id: int):
    for index, trip in enumerate(trips):
        if trip.id == trip_id:
            trips.pop(index)
            return
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")