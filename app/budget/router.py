from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.users.dependencies import get_current_user
from app.users.models import User
from app.budget.models import Expense
from app.budget.schemas import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse,
    CurrencyConversionResponse,
    BudgetStatisticsResponse,
    BudgetCurrencyStatistics,
    BudgetCategoryStatistics
)
from app.trip_members.permissions import check_trip_access
from app.budget.currency import CurrencyAPIError, get_exchange_rate
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal
import httpx


router = APIRouter(
    prefix="/trips/{trip_id}/expenses",
    tags=["Budget"]
)

def validate_expense_date(
    expense_date: date,
    trip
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
    trip = check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor")
    )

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
    check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor", "viewer")
    )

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
    "/convert",
    response_model=CurrencyConversionResponse
)
async def convert_expense_currency(
    trip_id: int,
    amount: Decimal = Query(gt=0),
    from_currency: Literal["EUR", "USD", "RUB"] = Query(...),
    to_currency: Literal["EUR", "USD", "RUB"] = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor", "viewer")
    )

    try:
        if from_currency == to_currency:
            rate = Decimal("1")
        else:
            rate = await get_exchange_rate(
                from_currency,
                to_currency
            )

        converted_amount = (amount * rate).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    except CurrencyAPIError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Currency service returned an invalid response"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Currency service is unavailable"
        )

    return CurrencyConversionResponse(
        original_amount=amount,
        original_currency=from_currency,
        converted_amount=converted_amount,
        converted_currency=to_currency,
        exchange_rate=rate
    )

@router.get(
    "/statistics",
    response_model=BudgetStatisticsResponse
)
def get_budget_statistics(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor", "viewer")
    )

    expenses = db.query(
        Expense.currency,
        Expense.category,
        func.sum(Expense.amount).label("amount"),
        func.count(Expense.id).label("expense_count")
    ).filter(
        Expense.trip_id == trip_id
    ).group_by(
        Expense.currency,
        Expense.category
    ).all()

    statistics = {}

    for expense in expenses:
        currency = expense.currency

        if currency not in statistics:
            statistics[currency] = {
                "total_amount": Decimal("0"),
                "expense_count": 0,
                "categories": []
            }

        statistics[currency]["total_amount"] += expense.amount
        statistics[currency]["expense_count"] += expense.expense_count

        statistics[currency]["categories"].append({
            "category": expense.category,
            "amount": expense.amount,
            "expense_count": expense.expense_count
        })

    currencies = []

    for currency, data in sorted(statistics.items()):
        total_amount = data["total_amount"]
        categories = []

        for category in sorted(data["categories"], key=lambda item: item["category"]):
            percentage = (
                category["amount"] / total_amount * Decimal("100")
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            categories.append(
                BudgetCategoryStatistics(
                    category=category["category"],
                    amount=category["amount"],
                    percentage=percentage,
                    expense_count=category["expense_count"]
                )
            )

        currencies.append(
            BudgetCurrencyStatistics(
                currency=currency,
                total_amount=total_amount,
                expense_count=data["expense_count"],
                categories=categories
            )
        )

    return BudgetStatisticsResponse(
        currencies=currencies,
        total_expenses_count=sum(
            currency.expense_count for currency in currencies
        )
    )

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
    check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor", "viewer")
    )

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
    trip = check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor")
    )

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
    check_trip_access(
        trip_id,
        current_user,
        db,
        ("owner", "editor")
    )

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