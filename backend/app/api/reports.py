from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.common import ApiResponse
from app.schemas.report import (
    SummaryResponse,
    CategoryBreakdownResponse,
    TrendResponse,
    BudgetComparisonResponse,
    MemberBreakdownResponse,
)
from app.services import report_service

router = APIRouter()


@router.get("/summary", response_model=ApiResponse[SummaryResponse])
async def get_summary(year: int, month: int | None = None, db: AsyncSession = Depends(get_db)):
    data = await report_service.get_summary(db, year, month)
    return ApiResponse(data=data)


@router.get("/category-breakdown", response_model=ApiResponse[CategoryBreakdownResponse])
async def get_category_breakdown(
    type: str = "expense", year: int = 2026, month: int | None = None, db: AsyncSession = Depends(get_db)
):
    data = await report_service.get_category_breakdown(db, type, year, month)
    return ApiResponse(data=data)


@router.get("/trend", response_model=ApiResponse[TrendResponse])
async def get_trend(
    year: int = 2026, month: int | None = None, granularity: str = "daily", db: AsyncSession = Depends(get_db)
):
    data = await report_service.get_trend(db, year, month, granularity)
    return ApiResponse(data=data)


@router.get("/budget-comparison", response_model=ApiResponse[BudgetComparisonResponse])
async def get_budget_comparison(year: int, month: int, db: AsyncSession = Depends(get_db)):
    data = await report_service.get_budget_comparison(db, year, month)
    return ApiResponse(data=data)


@router.get("/member-breakdown", response_model=ApiResponse[MemberBreakdownResponse])
async def get_member_breakdown(
    year: int, month: int, type: str = "expense", db: AsyncSession = Depends(get_db)
):
    data = await report_service.get_member_breakdown(db, year, month, type)
    return ApiResponse(data=data)
