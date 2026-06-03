from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class CategoryCreate(BaseModel):
    name: str
    type: str  # 'income' or 'expense'
    icon: str = ""
    color: str = "#909399"
    sort_order: int = 0


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    sort_order: Optional[int] = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    type: str
    icon: str
    color: str
    is_active: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
