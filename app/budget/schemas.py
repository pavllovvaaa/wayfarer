from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class ExpenseCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    currency: Literal["EUR", "USD", "RUB"]

    category: Literal[
        "transport",
        "accommodation",
        "food",
        "entertainment",
        "shopping",
        "other"
    ]

    expense_date: date

class ExpenseUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    currency: Literal["EUR", "USD", "RUB"] | None = None

    category: Literal[
        "transport",
        "accommodation",
        "food",
        "entertainment",
        "shopping",
        "other"
    ] | None = None

    expense_date: date | None = None

class ExpenseResponse(BaseModel):
    id: int
    trip_id: int
    title: str
    description: str | None
    amount: Decimal
    currency: str
    category: str
    expense_date: date

    model_config = ConfigDict(from_attributes=True)

class CurrencyConversionResponse(BaseModel):
    original_amount: Decimal
    original_currency: Literal["EUR", "USD", "RUB"]

    converted_amount: Decimal
    converted_currency: Literal["EUR", "USD", "RUB"]

    exchange_rate: Decimal

class BudgetCategoryStatistics(BaseModel):
    category: str
    amount: Decimal
    percentage: Decimal
    expense_count: int

class BudgetCurrencyStatistics(BaseModel):
    currency: Literal["EUR", "USD", "RUB"]
    total_amount: Decimal
    expense_count: int
    categories: list[BudgetCategoryStatistics]

class BudgetStatisticsResponse(BaseModel):
    currencies: list[BudgetCurrencyStatistics]
    total_expenses_count: int