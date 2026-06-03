from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.models.budget import Budget
from app.schemas.budget import BudgetCreate, BudgetUpdate, BudgetBatchRequest


async def list_budgets(db: AsyncSession, year: int, month: int) -> list[Budget]:
    stmt = select(Budget).where(Budget.year == year, Budget.month == month)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_budget(db: AsyncSession, budget_id: int) -> Budget | None:
    return await db.get(Budget, budget_id)


async def create_budget(db: AsyncSession, data: BudgetCreate) -> Budget:
    budget = Budget(**data.model_dump())
    db.add(budget)
    await db.commit()
    await db.refresh(budget)
    return budget


async def update_budget(db: AsyncSession, budget_id: int, data: BudgetUpdate) -> Budget | None:
    budget = await db.get(Budget, budget_id)
    if not budget:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(budget, key, value)
    await db.commit()
    await db.refresh(budget)
    return budget


async def delete_budget(db: AsyncSession, budget_id: int) -> bool:
    budget = await db.get(Budget, budget_id)
    if not budget:
        return False
    await db.delete(budget)
    await db.commit()
    return True


async def batch_set_budgets(db: AsyncSession, data: BudgetBatchRequest) -> list[Budget]:
    await db.execute(
        delete(Budget).where(Budget.year == data.year, Budget.month == data.month)
    )

    budgets = []
    for item in data.items:
        budget = Budget(
            category_id=item.category_id,
            amount=item.amount,
            year=data.year,
            month=data.month,
        )
        db.add(budget)
        budgets.append(budget)

    await db.commit()
    for b in budgets:
        await db.refresh(b)
    return budgets
