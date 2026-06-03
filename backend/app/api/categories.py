from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.common import ApiResponse
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.services import category_service

router = APIRouter()


@router.get("", response_model=ApiResponse[list[CategoryResponse]])
async def list_categories(
    type: str | None = None,
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
):
    categories = await category_service.list_categories(db, type, include_inactive)
    return ApiResponse(data=[CategoryResponse.model_validate(c) for c in categories])


@router.get("/{category_id}", response_model=ApiResponse[CategoryResponse])
async def get_category(category_id: int, db: AsyncSession = Depends(get_db)):
    category = await category_service.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return ApiResponse(data=CategoryResponse.model_validate(category))


@router.post("", response_model=ApiResponse[CategoryResponse])
async def create_category(data: CategoryCreate, db: AsyncSession = Depends(get_db)):
    category = await category_service.create_category(db, data)
    return ApiResponse(data=CategoryResponse.model_validate(category))


@router.put("/{category_id}", response_model=ApiResponse[CategoryResponse])
async def update_category(category_id: int, data: CategoryUpdate, db: AsyncSession = Depends(get_db)):
    category = await category_service.update_category(db, category_id, data)
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return ApiResponse(data=CategoryResponse.model_validate(category))


@router.delete("/{category_id}", response_model=ApiResponse)
async def delete_category(category_id: int, db: AsyncSession = Depends(get_db)):
    success = await category_service.delete_category(db, category_id)
    if not success:
        raise HTTPException(status_code=404, detail="分类不存在")
    return ApiResponse(message="已停用")
