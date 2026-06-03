from decimal import Decimal
from pydantic import BaseModel


class SummaryResponse(BaseModel):
    total_income: Decimal = Decimal("0")
    total_expense: Decimal = Decimal("0")
    balance: Decimal = Decimal("0")
    period: str


class CategoryBreakdownItem(BaseModel):
    category_id: int
    category_name: str
    color: str
    amount: Decimal
    percentage: float


class CategoryBreakdownResponse(BaseModel):
    items: list[CategoryBreakdownItem]


class TrendResponse(BaseModel):
    labels: list[str]
    income: list[Decimal]
    expense: list[Decimal]


class BudgetComparisonItem(BaseModel):
    category_id: int
    category_name: str
    color: str
    budget: Decimal
    actual: Decimal
    remaining: Decimal
    usage_rate: float


class BudgetComparisonResponse(BaseModel):
    items: list[BudgetComparisonItem]


class MemberBreakdownItem(BaseModel):
    member_id: int
    member_name: str
    color: str
    amount: Decimal
    percentage: float


class MemberBreakdownResponse(BaseModel):
    items: list[MemberBreakdownItem]
