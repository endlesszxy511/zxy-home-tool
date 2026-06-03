from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Boolean, Integer
from app.models import Base


class FamilyMember(Base):
    __tablename__ = "family_members"

    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    avatar: Mapped[str] = mapped_column(String(10), default="")
    color: Mapped[str] = mapped_column(String(7), default="#409EFF")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
