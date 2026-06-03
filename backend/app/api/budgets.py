from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.common import ApiResponse
from app.schemas.budget import BudgetCreate, BudgetUpdate, BudgetBatchRequest, BudgetResponse
from app.services import budget_service

router = APIRouter()


@router.get("", response_model=ApiResponse[list[BudgetResponse]])
async def list_budgets(year: int, month: int, db: AsyncSession = Depends(get_db)):
    budgets = await budget_service.list_budgets(db, year, month)
    return ApiResponse(data=[BudgetResponse.model_validate(b) for b in budgets])


@router.get("/{budget_id}", response_model=ApiResponse[BudgetResponse])
async def get_budget(budget_id: int, db: AsyncSession = Depends(get_db)):
    budget = await budget_service.get_budget(db, budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="预算不存在")
    return ApiResponse(data=BudgetResponse.model_validate(budget))


@router.post("", response_model=ApiResponse[BudgetResponse])
async def create_budget(data: BudgetCreate, db: AsyncSession = Depends(get_db)):
    budget = await budget_service.create_budget(db, data)
    return ApiResponse(data=BudgetResponse.model_validate(budget))


@router.put("/{budget_id}", response_model=ApiResponse[BudgetResponse])
async def update_budget(budget_id: int, data: BudgetUpdate, db: AsyncSession = Depends(get_db)):
    budget = await budget_service.update_budget(db, budget_id, data)
    if not budget:
        raise HTTPException(status_code=404, detail="预算不存在")
    return ApiResponse(data=BudgetResponse.model_validate(budget))


@router.delete("/{budget_id}", response_model=ApiResponse)
async def delete_budget(budget_id: int, db: AsyncSession = Depends(get_db)):
    success = await budget_service.delete_budget(db, budget_id)
    if not success:
        raise HTTPException(status_code=404, detail="预算不存在")
    return ApiResponse(message="已删除")


@router.post("/batch", response_model=ApiResponse[list[BudgetResponse]])
async def batch_set_budgets(data: BudgetBatchRequest, db: AsyncSession = Depends(get_db)):
    budgets = await budget_service.batch_set_budgets(db, data)
    return ApiResponse(data=[BudgetResponse.model_validate(b) for b in budgets])
