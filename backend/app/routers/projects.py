from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_db
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectModuleCreate, ProjectModuleUpdate, ProjectModuleResponse
from app.services import project_service
from app.routers.auth import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/projects", tags=["项目管理"])

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    existing_project = await project_service.get_project_by_code(db, project_data.code)
    if existing_project:
        raise HTTPException(status_code=400, detail="项目代码已存在")
    
    return await project_service.create_project(db, project_data)

@router.get("/", response_model=List[ProjectResponse])
async def read_projects(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    projects = await project_service.get_projects(db, skip=skip, limit=limit)
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
async def read_project(
    project_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    project = await project_service.get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="项目不存在")
    return project

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int, 
    project_data: ProjectUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    project = await project_service.get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    updated_project = await project_service.update_project(db, project_id, project_data)
    return updated_project

@router.delete("/{project_id}")
async def delete_project(
    project_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    project = await project_service.get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    success = await project_service.delete_project(db, project_id)
    return {"message": "项目已删除", "success": success}

@router.post("/{project_id}/modules/", response_model=ProjectModuleResponse, status_code=status.HTTP_201_CREATED)
async def create_module(
    project_id: int,
    module_data: ProjectModuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    project = await project_service.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    module_data.project_id = project_id
    return await project_service.create_module(db, module_data)

@router.get("/{project_id}/modules/", response_model=List[ProjectModuleResponse])
async def read_modules(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    project = await project_service.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    modules = await project_service.get_modules_by_project(db, project_id)
    return modules

@router.get("/modules/{module_id}", response_model=ProjectModuleResponse)
async def read_module(
    module_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    module = await project_service.get_module_by_id(db, module_id)
    if module is None:
        raise HTTPException(status_code=404, detail="模块不存在")
    return module

@router.put("/modules/{module_id}", response_model=ProjectModuleResponse)
async def update_module(
    module_id: int,
    module_data: ProjectModuleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    module = await project_service.get_module_by_id(db, module_id)
    if module is None:
        raise HTTPException(status_code=404, detail="模块不存在")
    
    updated_module = await project_service.update_module(db, module_id, module_data)
    return updated_module

@router.delete("/modules/{module_id}")
async def delete_module(
    module_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    module = await project_service.get_module_by_id(db, module_id)
    if module is None:
        raise HTTPException(status_code=404, detail="模块不存在")
    
    success = await project_service.delete_module(db, module_id)
    return {"message": "模块已删除", "success": success}
