from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.trips.route_models import TripRoute
from app.trips.route_schemas import TripRouteCreate, TripRouteResponse

router = APIRouter(
    prefix="/trips/{trip_id}/routes",
    tags=["Trip Routes"]
)

def get_owned_trip(trip_id: int, db: Session, current_user: User):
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

def validate_route_dates(
    trip_id: int,
    arrival_date,
    departure_date,
    db: Session,
    exclude_route_id: int | None = None
):
    routes = db.query(TripRoute).filter(
        TripRoute.trip_id == trip_id
    ).all()

    for route in routes:
        if exclude_route_id is not None and route.id == exclude_route_id:
            continue

        dates_overlap = (
            arrival_date < route.departure_date
            and departure_date > route.arrival_date
        )

        if dates_overlap:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Route dates overlap with another city"
            )

@router.post("/", response_model=TripRouteResponse, status_code=status.HTTP_201_CREATED)
def create_route(
    trip_id: int,
    route_data: TripRouteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = get_owned_trip(trip_id, db, current_user)

    if route_data.arrival_date < trip.start_date or route_data.departure_date > trip.end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Route dates must be within the trip dates"
        )

    validate_route_dates(
        trip_id=trip_id,
        arrival_date=route_data.arrival_date,
        departure_date=route_data.departure_date,
        db=db
    )

    existing_order = db.query(TripRoute).filter(
        TripRoute.trip_id == trip_id,
        TripRoute.order == route_data.order
    ).first()

    if existing_order:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Route order already exists"
        )

    new_route = TripRoute(
        trip_id=trip_id,
        **route_data.model_dump()
    )

    db.add(new_route)
    db.commit()
    db.refresh(new_route)

    return new_route

@router.get("/", response_model=list[TripRouteResponse])
def get_routes(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, db, current_user)

    return db.query(TripRoute).filter(
        TripRoute.trip_id == trip_id
    ).order_by(TripRoute.order.asc()).all()

@router.put("/{route_id}", response_model=TripRouteResponse)
def update_route(
    trip_id: int,
    route_id: int,
    route_data: TripRouteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = get_owned_trip(trip_id, db, current_user)

    route = db.query(TripRoute).filter(
        TripRoute.id == route_id,
        TripRoute.trip_id == trip_id
    ).first()

    if route is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )

    if route_data.arrival_date < trip.start_date or route_data.departure_date > trip.end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Route dates must be within the trip dates"
        )

    validate_route_dates(
        trip_id=trip_id,
        arrival_date=route_data.arrival_date,
        departure_date=route_data.departure_date,
        db=db,
        exclude_route_id=route_id
    )

    existing_order = db.query(TripRoute).filter(
        TripRoute.trip_id == trip_id,
        TripRoute.order == route_data.order,
        TripRoute.id != route_id
    ).first()

    if existing_order:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Route order already exists"
        )

    for key, value in route_data.model_dump().items():
        setattr(route, key, value)

    db.commit()
    db.refresh(route)

    return route

@router.delete("/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_route(
    trip_id: int,
    route_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, db, current_user)

    route = db.query(TripRoute).filter(
        TripRoute.id == route_id,
        TripRoute.trip_id == trip_id
    ).first()

    if route is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )

    db.delete(route)
    db.commit()

    return None