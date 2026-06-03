from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class MemberCreate(BaseModel):
    name: str
    avatar: str = ""
    color: str = "#409EFF"
    sort_order: int = 0


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    avatar: Optional[str] = None
    color: Optional[str] = None
    sort_order: Optional[int] = None


class MemberResponse(BaseModel):
    id: int
    name: str
    avatar: str
    color: str
    is_active: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
