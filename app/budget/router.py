
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.trips.models import Trip
from app.budget.models import Expense
from app.budget.schemas import ExpenseCreate, ExpenseUpdate, ExpenseResponse

router = APIRouter(
    prefix="/trips/{trip_id}/expenses",
    tags=["Budget"]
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

def validate_expense_date(
    expense_date: date,
    trip: Trip
):
    if not (
        trip.start_date <= expense_date <= trip.end_date
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expense date must be within trip dates"
        )

@router.post(
    "/",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED
)
def create_expense(
    trip_id: int,
    expense_data: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = get_owned_trip(trip_id, current_user, db)

    validate_expense_date(
        expense_data.expense_date,
        trip
    )

    expense = Expense(
        trip_id=trip_id,
        **expense_data.model_dump()
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense

@router.get(
    "/",
    response_model=list[ExpenseResponse]
)
def get_expenses(
    trip_id: int,
    expense_date: date | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    query = db.query(Expense).filter(
        Expense.trip_id == trip_id
    )

    if expense_date is not None:
        query = query.filter(
            Expense.expense_date == expense_date
        )

    if category is not None:
        query = query.filter(
            Expense.category == category
        )

    return query.order_by(
        Expense.expense_date,
        Expense.id
    ).all()

@router.get(
    "/{expense_id}",
    response_model=ExpenseResponse
)
def get_expense(
    trip_id: int,
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.trip_id == trip_id
    ).first()

    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    return expense

@router.patch(
    "/{expense_id}",
    response_model=ExpenseResponse
)
def update_expense(
    trip_id: int,
    expense_id: int,
    expense_data: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = get_owned_trip(trip_id, current_user, db)

    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.trip_id == trip_id
    ).first()

    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    update_data = expense_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    required_fields = [
        "title",
        "amount",
        "currency",
        "category",
        "expense_date"
    ]

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field} cannot be null"
            )

    new_expense_date = update_data.get(
        "expense_date",
        expense.expense_date
    )

    validate_expense_date(
        new_expense_date,
        trip
    )

    for field, value in update_data.items():
        setattr(expense, field, value)

    db.commit()
    db.refresh(expense)

    return expense

@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_expense(
    trip_id: int,
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_trip(trip_id, current_user, db)

    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.trip_id == trip_id
    ).first()

    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    db.delete(expense)
    db.commit()
