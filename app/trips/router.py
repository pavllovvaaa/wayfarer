from fastapi import APIRouter, status
from app.trips.schemas import TripCreate, TripResponse

router = APIRouter(
    prefix="/trips",
    tags=["Trips"]
)

trips: list[TripCreate] = []

next_trip_id = 1

@router.get("/", response_model=list[TripResponse])
async def get_trips():
    return trips

@router.post("/", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
async def create_trip(trip: TripCreate):
    global next_trip_id
    new_trip = TripResponse(id=next_trip_id, **trip.model_dump())
    trips.append(new_trip)
    next_trip_id += 1
    return new_trip