from typing import Optional
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class BudgetCreate(BaseModel):
    category_id: int
    amount: Decimal
    year: int
    month: int


class BudgetUpdate(BaseModel):
    amount: Optional[Decimal] = None


class BudgetBatchItem(BaseModel):
    category_id: int
    amount: Decimal


class BudgetBatchRequest(BaseModel):
    year: int
    month: int
    items: list[BudgetBatchItem]


class BudgetResponse(BaseModel):
    id: int
    category_id: int
    amount: Decimal
    year: int
    month: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
