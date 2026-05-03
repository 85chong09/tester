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

@router.post("/{bug_id}/copy", response_model=BugResponse)
async def copy_bug(
    bug_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    bug = await bug_service.get_bug_by_id(db, bug_id)
    if bug is None:
        raise HTTPException(status_code=404, detail="Bug不存在")
    
    new_bug = await bug_service.copy_bug(db, bug_id, current_user.id)
    return new_bug

@router.get("/stats/status")
async def get_stats_by_status(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    stats = await bug_service.get_stats_by_status(db, project_id)
    return stats

@router.get("/stats/severity")
async def get_stats_by_severity(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    stats = await bug_service.get_stats_by_severity(db, project_id)
    return stats

@router.get("/stats/assignee")
async def get_stats_by_assignee(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    stats = await bug_service.get_stats_by_assignee(db, project_id)
    return stats

@router.get("/stats/module")
async def get_stats_by_module(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    stats = await bug_service.get_stats_by_module(db, project_id)
    return stats

@router.get("/stats/creator")
async def get_stats_by_creator(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    stats = await bug_service.get_stats_by_creator(db, project_id)
    return stats

@router.get("/stats/all")
async def get_all_stats(
    project_id: Optional[int] = Query(None, description="项目ID过滤"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    status_stats = await bug_service.get_stats_by_status(db, project_id)
    severity_stats = await bug_service.get_stats_by_severity(db, project_id)
    assignee_stats = await bug_service.get_stats_by_assignee(db, project_id)
    module_stats = await bug_service.get_stats_by_module(db, project_id)
    creator_stats = await bug_service.get_stats_by_creator(db, project_id)
    
    return {
        "by_status": status_stats,
        "by_severity": severity_stats,
        "by_assignee": assignee_stats,
        "by_module": module_stats,
        "by_creator": creator_stats
    }
