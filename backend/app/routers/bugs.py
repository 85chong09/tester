from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_db
from app.schemas.bug import (
    BugCreate, BugUpdate, BugResponse, BugDetailResponse,
    BugCommentCreate, BugCommentResponse
)
from app.models.bug import BugStatus
from app.services import bug_service, project_service
from app.routers.auth import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/bugs", tags=["Bug管理"])

@router.post("/", response_model=BugResponse, status_code=status.HTTP_201_CREATED)
async def create_bug(
    bug_data: BugCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    project = await project_service.get_project_by_id(db, bug_data.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    return await bug_service.create_bug(db, bug_data, current_user.id)

@router.get("/", response_model=List[BugResponse])
async def read_bugs(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    status: Optional[BugStatus] = Query(None, description="状态过滤"),
    keyword: Optional[str] = Query(None, description="关键词搜索（标题或描述）"),
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bugs = await bug_service.get_bugs(
        db, 
        project_id=project_id, 
        status=status, 
        keyword=keyword,
        skip=skip, 
        limit=limit
    )
    return bugs

@router.get("/{bug_id}", response_model=BugDetailResponse)
async def read_bug(
    bug_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    return bug

@router.put("/{bug_id}", response_model=BugResponse)
async def update_bug(
    bug_id: int, 
    bug_data: BugUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    updated_bug = await bug_service.update_bug(db, bug_id, bug_data, current_user.id)
    return updated_bug

@router.post("/{bug_id}/assign", response_model=BugResponse)
async def assign_bug(
    bug_id: int,
    assigned_to: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    update_data = BugUpdate(assigned_to=assigned_to, status=BugStatus.ASSIGNED)
    updated_bug = await bug_service.update_bug(db, bug_id, update_data, current_user.id)
    return updated_bug

@router.post("/{bug_id}/fix", response_model=BugResponse)
async def fix_bug(
    bug_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    update_data = BugUpdate(status=BugStatus.FIXED)
    updated_bug = await bug_service.update_bug(db, bug_id, update_data, current_user.id)
    return updated_bug

@router.post("/{bug_id}/close", response_model=BugResponse)
async def close_bug(
    bug_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    update_data = BugUpdate(status=BugStatus.CLOSED)
    updated_bug = await bug_service.update_bug(db, bug_id, update_data, current_user.id)
    return updated_bug

@router.post("/{bug_id}/reopen", response_model=BugResponse)
async def reopen_bug(
    bug_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    update_data = BugUpdate(status=BugStatus.REOPENED)
    updated_bug = await bug_service.update_bug(db, bug_id, update_data, current_user.id)
    return updated_bug

@router.post("/{bug_id}/comments/", response_model=BugCommentResponse)
async def add_comment(
    bug_id: int,
    comment_data: BugCommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    comment = await bug_service.add_comment(db, bug_id, comment_data, current_user.id)
    return comment

@router.get("/{bug_id}/comments/", response_model=List[BugCommentResponse])
async def get_bug_comments(
    bug_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    comments = await bug_service.get_bug_comments(db, bug_id)
    return comments
