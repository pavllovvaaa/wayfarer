from datetime import date, time
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.trips.route_models import TripRoute
from app.itinerary.models import ItineraryItem
from app.itinerary.schemas import ItineraryItemCreate, ItineraryItemUpdate, ItineraryItemResponse

router = APIRouter(
    prefix="/trips/{trip_id}/itinerary",
    tags=["Itinerary"]
)

def get_owned_trip(
    trip_id: int,
    current_user: User,
    db: Session
) -> Trip:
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

def validate_item_date(
    item_date: date,
    trip: Trip
):
    if not trip.start_date <= item_date <= trip.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Itinerary item date must be within trip dates"
        )

def validate_route(
    route_id: int | None,
    trip: Trip,
    db: Session
):
    if route_id is None:
        return None

    route = db.query(TripRoute).filter(
        TripRoute.id == route_id,
        TripRoute.trip_id == trip.id
    ).first()

    if route is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found in this trip"
        )

    return route

def validate_route_date(
    item_date: date,
    route: TripRoute | None
):
    if route is None:
        return

    if not route.arrival_date <= item_date <= route.departure_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Itinerary item date must be within route dates"
        )

def validate_item_order(
    trip_id: int,
    item_date: date,
    item_order: int,
    db: Session,
    exclude_item_id: int | None = None
):
    query = db.query(ItineraryItem).filter(
        ItineraryItem.trip_id == trip_id,
        ItineraryItem.item_date == item_date,
        ItineraryItem.order == item_order
    )

    if exclude_item_id is not None:
        query = query.filter(
            ItineraryItem.id != exclude_item_id
        )

    if query.first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This order is already used for this date"
        )

def validate_item_time_overlap(
    trip_id: int,
    item_date: date,
    start_time: time | None,
    end_time: time | None,
    db: Session,
    exclude_item_id: int | None = None
):
    if start_time is None or end_time is None:
        return

    if end_time <= start_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End time must be later than start time"
        )

    query = db.query(ItineraryItem).filter(
        ItineraryItem.trip_id == trip_id,
        ItineraryItem.item_date == item_date,
        ItineraryItem.start_time.isnot(None),
        ItineraryItem.end_time.isnot(None),
        ItineraryItem.start_time < end_time,
        ItineraryItem.end_time > start_time
    )

    if exclude_item_id is not None:
        query = query.filter(
            ItineraryItem.id != exclude_item_id
        )

    if query.first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This time overlaps with another itinerary item"
        )

@router.post(
    "/",
    response_model=ItineraryItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_itinerary_item(
    trip_id: int,
    item_data: ItineraryItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = get_owned_trip(
        trip_id,
        current_user,
        db
    )

    validate_item_date(
        item_data.item_date,
        trip
    )

    route = validate_route(
        item_data.route_id,
        trip,
        db
    )

    validate_route_date(
        item_data.item_date,
        route
    )

    validate_item_order(
        trip_id,
        item_data.item_date,
        item_data.order,
        db
    )

    validate_item_time_overlap(
        trip_id,
        item_data.item_date,
        item_data.start_time,
        item_data.end_time,
        db
    )

    new_item = ItineraryItem(
        trip_id=trip_id,
        **item_data.model_dump()
    )

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return new_item

@router.get(
    "/",
    response_model=list[ItineraryItemResponse]
)
def get_itinerary(
    trip_id: int,
    item_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(
        trip_id,
        current_user,
        db
    )

    query = db.query(ItineraryItem).filter(
        ItineraryItem.trip_id == trip_id
    )

    if item_date is not None:
        query = query.filter(
            ItineraryItem.item_date == item_date
        )

    items = query.order_by(
        ItineraryItem.item_date,
        ItineraryItem.start_time,
        ItineraryItem.order
    ).all()

    return items

@router.get(
    "/{item_id}",
    response_model=ItineraryItemResponse
)
def get_itinerary_item(
    trip_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(
        trip_id,
        current_user,
        db
    )

    item = db.query(ItineraryItem).filter(
        ItineraryItem.id == item_id,
        ItineraryItem.trip_id == trip_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary item not found"
        )

    return item

@router.patch(
    "/{item_id}",
    response_model=ItineraryItemResponse
)
def update_itinerary_item(
    trip_id: int,
    item_id: int,
    item_data: ItineraryItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = get_owned_trip(
        trip_id,
        current_user,
        db
    )

    item = db.query(ItineraryItem).filter(
        ItineraryItem.id == item_id,
        ItineraryItem.trip_id == trip_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary item not found"
        )

    update_data = item_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    required_fields = {"title", "item_date", "category", "order"}

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field} cannot be null"
            )

    new_date = update_data.get("item_date", item.item_date)
    new_start_time = update_data.get("start_time", item.start_time)
    new_end_time = update_data.get("end_time", item.end_time)
    new_order = update_data.get("order", item.order)
    new_route_id = update_data.get("route_id", item.route_id)

    route = validate_route(
        new_route_id,
        trip,
        db
    )

    validate_item_date(new_date, trip)
    validate_route_date(new_date, route)

    validate_item_order(
        trip_id,
        new_date,
        new_order,
        db,
        exclude_item_id=item.id
    )

    validate_item_time_overlap(
        trip_id,
        new_date,
        new_start_time,
        new_end_time,
        db,
        exclude_item_id=item.id
    )

    for field, value in update_data.items():
        setattr(item, field, value)

    db.commit()
    db.refresh(item)

    return item

@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_itinerary_item(
    trip_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(
        trip_id,
        current_user,
        db
    )

    item = db.query(ItineraryItem).filter(
        ItineraryItem.id == item_id,
        ItineraryItem.trip_id == trip_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary item not found"
        )

    db.delete(item)
    db.commit()

    return None