from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None

class RoleCreate(RoleBase):
    pass

class RoleResponse(RoleBase):
    id: int
    
    class Config:
        from_attributes = True

class UserBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[int] = 1

class UserCreate(UserBase):
    password: str
    role_id: Optional[int] = None
    is_superuser: Optional[int] = 0

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[int] = None
    password: Optional[str] = None

class UserResponse(UserBase):
    id: int
    role_id: Optional[int]
    is_superuser: int
    created_at: datetime
    updated_at: datetime
    role: Optional[RoleResponse] = None
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None
