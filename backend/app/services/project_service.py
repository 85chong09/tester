from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
from app.models.project import Project, ProjectModule
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectModuleCreate, ProjectModuleUpdate

async def create_project(db: AsyncSession, project_data: ProjectCreate) -> Project:
    db_project = Project(
        name=project_data.name,
        code=project_data.code,
        description=project_data.description,
        manager_id=project_data.manager_id,
        is_active=project_data.is_active
    )
    db.add(db_project)
    await db.commit()
    await db.refresh(db_project)
    return db_project

async def get_projects(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Project]:
    result = await db.execute(
        select(Project).offset(skip).limit(limit)
    )
    return result.scalars().all()

async def get_project_by_id(db: AsyncSession, project_id: int) -> Optional[Project]:
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    return result.scalar_one_or_none()

async def get_project_by_code(db: AsyncSession, code: str) -> Optional[Project]:
    result = await db.execute(
        select(Project).where(Project.code == code)
    )
    return result.scalar_one_or_none()

async def update_project(db: AsyncSession, project_id: int, project_data: ProjectUpdate) -> Optional[Project]:
    db_project = await get_project_by_id(db, project_id)
    if not db_project:
        return None
    
    update_data = project_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_project, key, value)
    
    await db.commit()
    await db.refresh(db_project)
    return db_project

async def delete_project(db: AsyncSession, project_id: int) -> bool:
    db_project = await get_project_by_id(db, project_id)
    if not db_project:
        return False
    
    await db.delete(db_project)
    await db.commit()
    return True

async def create_module(db: AsyncSession, module_data: ProjectModuleCreate) -> ProjectModule:
    db_module = ProjectModule(
        name=module_data.name,
        description=module_data.description,
        project_id=module_data.project_id,
        is_active=module_data.is_active
    )
    db.add(db_module)
    await db.commit()
    await db.refresh(db_module)
    return db_module

async def get_modules_by_project(db: AsyncSession, project_id: int) -> List[ProjectModule]:
    result = await db.execute(
        select(ProjectModule).where(ProjectModule.project_id == project_id).order_by(ProjectModule.created_at.desc())
    )
    return result.scalars().all()

async def get_module_by_id(db: AsyncSession, module_id: int) -> Optional[ProjectModule]:
    result = await db.execute(
        select(ProjectModule).where(ProjectModule.id == module_id)
    )
    return result.scalar_one_or_none()

async def update_module(db: AsyncSession, module_id: int, module_data: ProjectModuleUpdate) -> Optional[ProjectModule]:
    db_module = await get_module_by_id(db, module_id)
    if not db_module:
        return None
    
    update_data = module_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_module, key, value)
    
    await db.commit()
    await db.refresh(db_module)
    return db_module

async def delete_module(db: AsyncSession, module_id: int) -> bool:
    db_module = await get_module_by_id(db, module_id)
    if not db_module:
        return False
    
    await db.delete(db_module)
    await db.commit()
    return True
