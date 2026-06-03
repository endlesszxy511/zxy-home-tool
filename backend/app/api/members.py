from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.common import ApiResponse
from app.schemas.member import MemberCreate, MemberUpdate, MemberResponse
from app.services import member_service

router = APIRouter()


@router.get("", response_model=ApiResponse[list[MemberResponse]])
async def list_members(
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
):
    members = await member_service.list_members(db, include_inactive)
    return ApiResponse(data=[MemberResponse.model_validate(m) for m in members])


@router.get("/{member_id}", response_model=ApiResponse[MemberResponse])
async def get_member(member_id: int, db: AsyncSession = Depends(get_db)):
    member = await member_service.get_member(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    return ApiResponse(data=MemberResponse.model_validate(member))


@router.post("", response_model=ApiResponse[MemberResponse])
async def create_member(data: MemberCreate, db: AsyncSession = Depends(get_db)):
    member = await member_service.create_member(db, data)
    return ApiResponse(data=MemberResponse.model_validate(member))


@router.put("/{member_id}", response_model=ApiResponse[MemberResponse])
async def update_member(member_id: int, data: MemberUpdate, db: AsyncSession = Depends(get_db)):
    member = await member_service.update_member(db, member_id, data)
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    return ApiResponse(data=MemberResponse.model_validate(member))


@router.delete("/{member_id}", response_model=ApiResponse)
async def delete_member(member_id: int, db: AsyncSession = Depends(get_db)):
    success = await member_service.delete_member(db, member_id)
    if not success:
        raise HTTPException(status_code=404, detail="成员不存在")
    return ApiResponse(message="已停用")
