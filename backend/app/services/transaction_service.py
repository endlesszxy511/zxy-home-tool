from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate, TransactionUpdate


async def list_transactions(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    type: str | None = None,
    category_id: int | None = None,
    member_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    keyword: str | None = None,
) -> tuple[list[Transaction], int]:
    stmt = select(Transaction)
    count_stmt = select(func.count()).select_from(Transaction)

    for condition in _build_filters(type, category_id, member_id, start_date, end_date, keyword):
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = stmt.order_by(Transaction.date.desc(), Transaction.id.desc())
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    items = list(result.scalars().all())

    return items, total


async def get_transaction(db: AsyncSession, transaction_id: int) -> Transaction | None:
    return await db.get(Transaction, transaction_id)


async def create_transaction(db: AsyncSession, data: TransactionCreate) -> Transaction:
    transaction = Transaction(**data.model_dump())
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def update_transaction(
    db: AsyncSession, transaction_id: int, data: TransactionUpdate
) -> Transaction | None:
    transaction = await db.get(Transaction, transaction_id)
    if not transaction:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(transaction, key, value)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def delete_transaction(db: AsyncSession, transaction_id: int) -> bool:
    transaction = await db.get(Transaction, transaction_id)
    if not transaction:
        return False
    await db.delete(transaction)
    await db.commit()
    return True


async def get_transactions_for_export(
    db: AsyncSession,
    type: str | None = None,
    category_id: int | None = None,
    member_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    keyword: str | None = None,
) -> list[Transaction]:
    stmt = select(Transaction)
    for condition in _build_filters(type, category_id, member_id, start_date, end_date, keyword):
        stmt = stmt.where(condition)
    stmt = stmt.order_by(Transaction.date.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


def _build_filters(type, category_id, member_id, start_date, end_date, keyword):
    conditions = []
    if type:
        conditions.append(Transaction.type == type)
    if category_id:
        conditions.append(Transaction.category_id == category_id)
    if member_id:
        conditions.append(Transaction.member_id == member_id)
    if start_date:
        conditions.append(Transaction.date >= start_date)
    if end_date:
        conditions.append(Transaction.date <= end_date)
    if keyword:
        conditions.append(Transaction.note.contains(keyword))
    return conditions
