from decimal import Decimal
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.budget import Budget
from app.models.member import FamilyMember
from app.schemas.report import (
    SummaryResponse,
    CategoryBreakdownResponse,
    CategoryBreakdownItem,
    TrendResponse,
    BudgetComparisonResponse,
    BudgetComparisonItem,
    MemberBreakdownResponse,
    MemberBreakdownItem,
)


def _date_range(year: int, month: int | None = None) -> tuple[date, date]:
    if month:
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month + 1, 1)
        return start, end
    return date(year, 1, 1), date(year + 1, 1, 1)


async def get_summary(db: AsyncSession, year: int, month: int | None = None) -> SummaryResponse:
    start, end = _date_range(year, month)
    stmt = (
        select(Transaction.type, func.sum(Transaction.amount))
        .where(Transaction.date >= start, Transaction.date < end)
        .group_by(Transaction.type)
    )
    result = await db.execute(stmt)
    totals = {row[0]: row[1] for row in result.all()}

    income = totals.get("income", Decimal("0"))
    expense = totals.get("expense", Decimal("0"))
    period = f"{year}-{month:02d}" if month else str(year)

    return SummaryResponse(
        total_income=income,
        total_expense=expense,
        balance=income - expense,
        period=period,
    )


async def get_category_breakdown(
    db: AsyncSession, type: str, year: int, month: int | None = None
) -> CategoryBreakdownResponse:
    start, end = _date_range(year, month)
    stmt = (
        select(
            Category.id,
            Category.name,
            Category.color,
            func.sum(Transaction.amount).label("total"),
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(Transaction.type == type, Transaction.date >= start, Transaction.date < end)
        .group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
    )
    result = await db.execute(stmt)
    rows = result.all()

    grand_total = sum(r.total for r in rows) or Decimal("1")
    items = [
        CategoryBreakdownItem(
            category_id=r.id,
            category_name=r.name,
            color=r.color,
            amount=r.total,
            percentage=round(float(r.total / grand_total * 100), 1),
        )
        for r in rows
    ]
    return CategoryBreakdownResponse(items=items)


async def get_trend(
    db: AsyncSession, year: int, month: int | None = None, granularity: str = "daily"
) -> TrendResponse:
    if granularity == "monthly":
        stmt = (
            select(
                func.strftime("%Y-%m", Transaction.date).label("period"),
                Transaction.type,
                func.sum(Transaction.amount),
            )
            .where(func.strftime("%Y", Transaction.date) == str(year))
            .group_by("period", Transaction.type)
            .order_by("period")
        )
        result = await db.execute(stmt)
        rows = result.all()

        labels = [f"{year}-{m:02d}" for m in range(1, 13)]
        income_map = {r.period: r[2] for r in rows if r.type == "income"}
        expense_map = {r.period: r[2] for r in rows if r.type == "expense"}
    else:
        start, end = _date_range(year, month)
        stmt = (
            select(
                func.strftime("%Y-%m-%d", Transaction.date).label("period"),
                Transaction.type,
                func.sum(Transaction.amount),
            )
            .where(Transaction.date >= start, Transaction.date < end)
            .group_by("period", Transaction.type)
            .order_by("period")
        )
        result = await db.execute(stmt)
        rows = result.all()

        if month:
            import calendar
            days = calendar.monthrange(year, month)[1]
            labels = [f"{year}-{month:02d}-{d:02d}" for d in range(1, days + 1)]
        else:
            labels = sorted(set(r.period for r in rows))

        income_map = {r.period: r[2] for r in rows if r.type == "income"}
        expense_map = {r.period: r[2] for r in rows if r.type == "expense"}

    return TrendResponse(
        labels=labels,
        income=[income_map.get(l, Decimal("0")) for l in labels],
        expense=[expense_map.get(l, Decimal("0")) for l in labels],
    )


async def get_budget_comparison(
    db: AsyncSession, year: int, month: int
) -> BudgetComparisonResponse:
    start, end = _date_range(year, month)

    actual_stmt = (
        select(
            Transaction.category_id,
            func.sum(Transaction.amount).label("actual"),
        )
        .where(
            Transaction.type == "expense",
            Transaction.date >= start,
            Transaction.date < end,
        )
        .group_by(Transaction.category_id)
    )
    actual_result = await db.execute(actual_stmt)
    actual_map = {r.category_id: r.actual for r in actual_result.all()}

    budget_stmt = select(Budget, Category.name, Category.color).join(
        Category, Budget.category_id == Category.id
    ).where(Budget.year == year, Budget.month == month)
    budget_result = await db.execute(budget_stmt)

    items = []
    for budget, cat_name, cat_color in budget_result.all():
        actual = actual_map.get(budget.category_id, Decimal("0"))
        items.append(
            BudgetComparisonItem(
                category_id=budget.category_id,
                category_name=cat_name,
                color=cat_color,
                budget=budget.amount,
                actual=actual,
                remaining=budget.amount - actual,
                usage_rate=round(float(actual / budget.amount * 100), 1) if budget.amount else 0,
            )
        )

    return BudgetComparisonResponse(items=items)


async def get_member_breakdown(
    db: AsyncSession, year: int, month: int, type: str = "expense"
) -> MemberBreakdownResponse:
    start, end = _date_range(year, month)
    stmt = (
        select(
            FamilyMember.id,
            FamilyMember.name,
            FamilyMember.color,
            func.sum(Transaction.amount).label("total"),
        )
        .join(Transaction, Transaction.member_id == FamilyMember.id)
        .where(Transaction.type == type, Transaction.date >= start, Transaction.date < end)
        .group_by(FamilyMember.id, FamilyMember.name, FamilyMember.color)
        .order_by(func.sum(Transaction.amount).desc())
    )
    result = await db.execute(stmt)
    rows = result.all()

    grand_total = sum(r.total for r in rows) or Decimal("1")
    items = [
        MemberBreakdownItem(
            member_id=r.id,
            member_name=r.name,
            color=r.color,
            amount=r.total,
            percentage=round(float(r.total / grand_total * 100), 1),
        )
        for r in rows
    ]
    return MemberBreakdownResponse(items=items)
