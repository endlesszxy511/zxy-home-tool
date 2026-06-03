from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import async_session
from app.models.category import Category


DEFAULT_CATEGORIES = [
    {"name": "餐饮", "type": "expense", "icon": "🍜", "color": "#FF6384", "sort_order": 1},
    {"name": "交通", "type": "expense", "icon": "🚗", "color": "#FF9F40", "sort_order": 2},
    {"name": "住房", "type": "expense", "icon": "🏠", "color": "#FFCE56", "sort_order": 3},
    {"name": "水电燃气", "type": "expense", "icon": "💡", "color": "#4BC0C0", "sort_order": 4},
    {"name": "购物", "type": "expense", "icon": "🛒", "color": "#36A2EB", "sort_order": 5},
    {"name": "娱乐", "type": "expense", "icon": "🎮", "color": "#9966FF", "sort_order": 6},
    {"name": "医疗", "type": "expense", "icon": "🏥", "color": "#FF6384", "sort_order": 7},
    {"name": "教育", "type": "expense", "icon": "📚", "color": "#C9CBCF", "sort_order": 8},
    {"name": "通讯", "type": "expense", "icon": "📱", "color": "#4DC9F6", "sort_order": 9},
    {"name": "其他支出", "type": "expense", "icon": "📦", "color": "#909399", "sort_order": 10},
    {"name": "工资", "type": "income", "icon": "💰", "color": "#67C23A", "sort_order": 1},
    {"name": "奖金", "type": "income", "icon": "🎁", "color": "#E6A23C", "sort_order": 2},
    {"name": "投资收益", "type": "income", "icon": "📈", "color": "#409EFF", "sort_order": 3},
    {"name": "兼职", "type": "income", "icon": "💼", "color": "#F56C6C", "sort_order": 4},
    {"name": "其他收入", "type": "income", "icon": "📥", "color": "#909399", "sort_order": 5},
]


async def seed_default_data():
    async with async_session() as session:
        result = await session.execute(select(Category).limit(1))
        if result.scalar_one_or_none() is not None:
            return

        for item in DEFAULT_CATEGORIES:
            session.add(Category(**item))
        await session.commit()
