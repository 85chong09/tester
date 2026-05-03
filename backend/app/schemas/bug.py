from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.bug import BugStatus, BugSeverity, BugPriority

class BugBase(BaseModel):
    title: str
    description: Optional[str] = None
    severity: BugSeverity = BugSeverity.MEDIUM
    priority: BugPriority = BugPriority.MEDIUM
    project_id: int
    module_id: Optional[int] = None
    environment: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    expected_result: Optional[str] = None
    actual_result: Optional[str] = None

class BugCreate(BugBase):
    assigned_to: Optional[int] = None

class BugUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[BugSeverity] = None
    priority: Optional[BugPriority] = None
    status: Optional[BugStatus] = None
    module_id: Optional[int] = None
    assigned_to: Optional[int] = None
    environment: Optional[str] = None
    steps_to_reproduce: Optional[str] = None
    expected_result: Optional[str] = None
    actual_result: Optional[str] = None
    is_active: Optional[int] = None

class BugCommentBase(BaseModel):
    content: str

class BugCommentCreate(BugCommentBase):
    pass

class BugCommentResponse(BugCommentBase):
    id: int
    bug_id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class BugHistoryResponse(BaseModel):
    id: int
    bug_id: int
    user_id: int
    action: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    field_name: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class BugResponse(BugBase):
    id: int
    status: BugStatus
    created_by: int
    assigned_to: Optional[int] = None
    is_active: int
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class BugDetailResponse(BugResponse):
    comments: List[BugCommentResponse] = []
    history: List[BugHistoryResponse] = []
