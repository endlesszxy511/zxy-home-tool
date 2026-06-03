from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.member import FamilyMember
from app.schemas.member import MemberCreate, MemberUpdate


async def list_members(db: AsyncSession, include_inactive: bool = False) -> list[FamilyMember]:
    stmt = select(FamilyMember).order_by(FamilyMember.sort_order)
    if not include_inactive:
        stmt = stmt.where(FamilyMember.is_active == True)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_member(db: AsyncSession, member_id: int) -> FamilyMember | None:
    return await db.get(FamilyMember, member_id)


async def create_member(db: AsyncSession, data: MemberCreate) -> FamilyMember:
    member = FamilyMember(**data.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


async def update_member(db: AsyncSession, member_id: int, data: MemberUpdate) -> FamilyMember | None:
    member = await db.get(FamilyMember, member_id)
    if not member:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(member, key, value)
    await db.commit()
    await db.refresh(member)
    return member


async def delete_member(db: AsyncSession, member_id: int) -> bool:
    member = await db.get(FamilyMember, member_id)
    if not member:
        return False
    member.is_active = False
    await db.commit()
    return True
