from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import io

from app.database import get_db
from app.schemas.common import ApiResponse, PaginatedResponse, PaginatedData
from app.schemas.transaction import TransactionCreate, TransactionUpdate, TransactionResponse
from app.services import transaction_service, export_service
from app.models.category import Category
from app.models.member import FamilyMember

router = APIRouter()


@router.get("", response_model=PaginatedResponse[TransactionResponse])
async def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: str | None = None,
    category_id: int | None = None,
    member_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    keyword: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    items, total = await transaction_service.list_transactions(
        db, page, page_size, type, category_id, member_id, start_date, end_date, keyword
    )
    return PaginatedResponse(
        data=PaginatedData(
            items=[TransactionResponse.model_validate(t) for t in items],
            total=total,
            page=page,
            page_size=page_size,
        )
    )


@router.get("/export")
async def export_transactions(
    type: str | None = None,
    category_id: int | None = None,
    member_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    keyword: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    transactions = await transaction_service.get_transactions_for_export(
        db, type, category_id, member_id, start_date, end_date, keyword
    )

    cat_ids = {t.category_id for t in transactions if t.category_id}
    member_ids = {t.member_id for t in transactions if t.member_id}

    categories = {}
    if cat_ids:
        result = await db.execute(select(Category).where(Category.id.in_(cat_ids)))
        categories = {c.id: c for c in result.scalars().all()}

    members = {}
    if member_ids:
        result = await db.execute(select(FamilyMember).where(FamilyMember.id.in_(member_ids)))
        members = {m.id: m for m in result.scalars().all()}

    excel_bytes = export_service.generate_excel(transactions, categories, members)

    filename = "transactions.xlsx"
    if start_date:
        filename = f"transactions_{start_date.isoformat()}.xlsx"

    return StreamingResponse(
        io.BytesIO(excel_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{transaction_id}", response_model=ApiResponse[TransactionResponse])
async def get_transaction(transaction_id: int, db: AsyncSession = Depends(get_db)):
    transaction = await transaction_service.get_transaction(db, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="记录不存在")
    return ApiResponse(data=TransactionResponse.model_validate(transaction))


@router.post("", response_model=ApiResponse[TransactionResponse])
async def create_transaction(data: TransactionCreate, db: AsyncSession = Depends(get_db)):
    transaction = await transaction_service.create_transaction(db, data)
    return ApiResponse(data=TransactionResponse.model_validate(transaction))


@router.put("/{transaction_id}", response_model=ApiResponse[TransactionResponse])
async def update_transaction(
    transaction_id: int, data: TransactionUpdate, db: AsyncSession = Depends(get_db)
):
    transaction = await transaction_service.update_transaction(db, transaction_id, data)
    if not transaction:
        raise HTTPException(status_code=404, detail="记录不存在")
    return ApiResponse(data=TransactionResponse.model_validate(transaction))


@router.delete("/{transaction_id}", response_model=ApiResponse)
async def delete_transaction(transaction_id: int, db: AsyncSession = Depends(get_db)):
    success = await transaction_service.delete_transaction(db, transaction_id)
    if not success:
        raise HTTPException(status_code=404, detail="记录不存在")
    return ApiResponse(message="已删除")
