from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.models.bug import Bug, BugComment, BugHistory, BugStatus, BugSeverity
from app.models.user import User
from app.models.project import ProjectModule
from app.schemas.bug import BugCreate, BugUpdate, BugCommentCreate
from app.services.user_service import get_user_by_id
from app.services.project_service import get_project_by_id

async def create_bug(db: AsyncSession, bug_data: BugCreate, user_id: int) -> Bug:
    db_bug = Bug(
        title=bug_data.title,
        description=bug_data.description,
        status=BugStatus.OPEN,
        severity=bug_data.severity,
        priority=bug_data.priority,
        project_id=bug_data.project_id,
        created_by=user_id,
        assigned_to=bug_data.assigned_to,
        environment=bug_data.environment,
        steps_to_reproduce=bug_data.steps_to_reproduce,
        expected_result=bug_data.expected_result,
        actual_result=bug_data.actual_result
    )
    db.add(db_bug)
    await db.commit()
    await db.refresh(db_bug)
    
    await add_bug_history(db, db_bug.id, user_id, "create", None, None, "status")
    
    if bug_data.assigned_to:
        await add_bug_history(db, db_bug.id, user_id, "assign", None, str(bug_data.assigned_to), "assigned_to")
    
    return db_bug

async def get_bugs(db: AsyncSession, project_id: Optional[int] = None, 
                   status: Optional[BugStatus] = None,
                   keyword: Optional[str] = None,
                   skip: int = 0, limit: int = 100) -> List[Bug]:
    query = select(Bug).options(selectinload(Bug.project), 
                                 selectinload(Bug.module),
                                 selectinload(Bug.creator),
                                 selectinload(Bug.assignee))
    
    if project_id:
        query = query.where(Bug.project_id == project_id)
    if status:
        query = query.where(Bug.status == status)
    if keyword:
        keyword_pattern = f"%{keyword}%"
        query = query.where(
            Bug.title.ilike(keyword_pattern) | 
            Bug.description.ilike(keyword_pattern)
        )
    
    query = query.offset(skip).limit(limit).order_by(Bug.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()

async def get_bug_by_id(db: AsyncSession, bug_id: int) -> Optional[Bug]:
    result = await db.execute(
        select(Bug).options(
            selectinload(Bug.project),
            selectinload(Bug.creator),
            selectinload(Bug.assignee),
            selectinload(Bug.comments),
            selectinload(Bug.history)
        ).where(Bug.id == bug_id)
    )
    return result.scalar_one_or_none()

async def add_bug_history(db: AsyncSession, bug_id: int, user_id: int, 
                           action: str, old_value: Optional[str], 
                           new_value: Optional[str], field_name: Optional[str]):
    history = BugHistory(
        bug_id=bug_id,
        user_id=user_id,
        action=action,
        old_value=old_value,
        new_value=new_value,
        field_name=field_name
    )
    db.add(history)
    await db.commit()

async def update_bug(db: AsyncSession, bug_id: int, bug_data: BugUpdate, 
                     user_id: int) -> Optional[Bug]:
    db_bug = await get_bug_by_id(db, bug_id)
    if not db_bug:
        return None
    
    update_data = bug_data.model_dump(exclude_unset=True)
    
    field_mapping = {
        "status": "状态",
        "assigned_to": "指派人",
        "severity": "严重程度",
        "priority": "优先级",
        "title": "标题",
        "description": "描述"
    }
    
    for field, field_name in field_mapping.items():
        if field in update_data:
            old_value = str(getattr(db_bug, field)) if getattr(db_bug, field) else None
            new_value = str(update_data[field]) if update_data[field] else None
            
            if old_value != new_value:
                action = "update"
                if field == "status":
                    if update_data[field] == BugStatus.ASSIGNED:
                        action = "assign"
                    elif update_data[field] == BugStatus.CLOSED:
                        db_bug.closed_at = datetime.utcnow()
                        action = "close"
                    elif update_data[field] == BugStatus.FIXED:
                        action = "fix"
                    elif update_data[field] == BugStatus.REOPENED:
                        action = "reopen"
                        db_bug.closed_at = None
                elif field == "assigned_to":
                    action = "assign"
                
                await add_bug_history(db, bug_id, user_id, action, old_value, new_value, field_name)
    
    for key, value in update_data.items():
        setattr(db_bug, key, value)
    
    await db.commit()
    await db.refresh(db_bug)
    return db_bug

async def add_comment(db: AsyncSession, bug_id: int, comment_data: BugCommentCreate, 
                      user_id: int) -> Optional[BugComment]:
    db_bug = await get_bug_by_id(db, bug_id)
    if not db_bug:
        return None
    
    comment = BugComment(
        bug_id=bug_id,
        user_id=user_id,
        content=comment_data.content
    )
    db.add(comment)
    await add_bug_history(db, bug_id, user_id, "comment", None, None, "comment")
    await db.commit()
    await db.refresh(comment)
    return comment

async def get_bug_comments(db: AsyncSession, bug_id: int) -> List[BugComment]:
    result = await db.execute(
        select(BugComment).where(BugComment.bug_id == bug_id).order_by(BugComment.created_at.desc())
    )
    return result.scalars().all()

async def copy_bug(db: AsyncSession, bug_id: int, user_id: int) -> Optional[Bug]:
    source_bug = await get_bug_by_id(db, bug_id)
    if not source_bug:
        return None
    
    new_bug = Bug(
        title=f"[复制] {source_bug.title}",
        description=source_bug.description,
        status=BugStatus.OPEN,
        severity=source_bug.severity,
        priority=source_bug.priority,
        project_id=source_bug.project_id,
        module_id=source_bug.module_id,
        created_by=user_id,
        assigned_to=source_bug.assigned_to,
        environment=source_bug.environment,
        steps_to_reproduce=source_bug.steps_to_reproduce,
        expected_result=source_bug.expected_result,
        actual_result=source_bug.actual_result
    )
    db.add(new_bug)
    await db.commit()
    await db.refresh(new_bug)
    
    await add_bug_history(db, new_bug.id, user_id, "copy", None, str(bug_id), "copy_from")
    
    return new_bug

async def get_stats_by_status(db: AsyncSession, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
    query = select(
        Bug.status,
        func.count(Bug.id).label('count')
    )
    
    if project_id:
        query = query.where(Bug.project_id == project_id)
    
    query = query.group_by(Bug.status)
    
    result = await db.execute(query)
    return [{"status": row.status.value, "count": row.count} for row in result.all()]

async def get_stats_by_severity(db: AsyncSession, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
    query = select(
        Bug.severity,
        func.count(Bug.id).label('count')
    )
    
    if project_id:
        query = query.where(Bug.project_id == project_id)
    
    query = query.group_by(Bug.severity)
    
    result = await db.execute(query)
    return [{"severity": row.severity.value, "count": row.count} for row in result.all()]

async def get_stats_by_assignee(db: AsyncSession, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
    query = select(
        Bug.assigned_to,
        User.username,
        User.full_name,
        func.count(Bug.id).label('count')
    ).join(User, Bug.assigned_to == User.id)
    
    if project_id:
        query = query.where(Bug.project_id == project_id)
    
    query = query.group_by(Bug.assigned_to, User.username, User.full_name)
    
    result = await db.execute(query)
    return [
        {
            "user_id": row.assigned_to,
            "username": row.username,
            "full_name": row.full_name,
            "count": row.count
        } for row in result.all()
    ]

async def get_stats_by_module(db: AsyncSession, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
    query = select(
        Bug.module_id,
        ProjectModule.name,
        func.count(Bug.id).label('count')
    ).outerjoin(ProjectModule, Bug.module_id == ProjectModule.id)
    
    if project_id:
        query = query.where(Bug.project_id == project_id)
    
    query = query.group_by(Bug.module_id, ProjectModule.name)
    
    result = await db.execute(query)
    stats = []
    for row in result.all():
        if row.module_id is None:
            stats.append({"module_id": None, "name": "未分配模块", "count": row.count})
        else:
            stats.append({"module_id": row.module_id, "name": row.name, "count": row.count})
    return stats

async def get_stats_by_creator(db: AsyncSession, project_id: Optional[int] = None) -> List[Dict[str, Any]]:
    query = select(
        Bug.created_by,
        User.username,
        User.full_name,
        func.count(Bug.id).label('count')
    ).join(User, Bug.created_by == User.id)
    
    if project_id:
        query = query.where(Bug.project_id == project_id)
    
    query = query.group_by(Bug.created_by, User.username, User.full_name)
    
    result = await db.execute(query)
    return [
        {
            "user_id": row.created_by,
            "username": row.username,
            "full_name": row.full_name,
            "count": row.count
        } for row in result.all()
    ]
