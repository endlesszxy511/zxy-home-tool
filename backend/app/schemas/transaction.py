from typing import Optional
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel


class TransactionCreate(BaseModel):
    type: str  # 'income' or 'expense'
    amount: Decimal
    category_id: int
    member_id: Optional[int] = None
    date: date
    note: str = ""


class TransactionUpdate(BaseModel):
    type: Optional[str] = None
    amount: Optional[Decimal] = None
    category_id: Optional[int] = None
    member_id: Optional[int] = None
    date: Optional[date] = None
    note: Optional[str] = None


class TransactionResponse(BaseModel):
    id: int
    type: str
    amount: Decimal
    category_id: int
    member_id: Optional[int]
    date: date
    note: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
