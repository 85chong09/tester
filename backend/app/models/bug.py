from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import enum

class BugStatus(str, enum.Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    FIXED = "fixed"
    VERIFIED = "verified"
    CLOSED = "closed"
    REOPENED = "reopened"

class BugSeverity(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class BugPriority(str, enum.Enum):
    URGENT = "urgent"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class Bug(Base):
    __tablename__ = "bugs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    status = Column(SQLEnum(BugStatus), default=BugStatus.OPEN, index=True)
    severity = Column(SQLEnum(BugSeverity), default=BugSeverity.MEDIUM)
    priority = Column(SQLEnum(BugPriority), default=BugPriority.MEDIUM)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    module_id = Column(Integer, ForeignKey("project_modules.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    environment = Column(String(200))
    steps_to_reproduce = Column(Text)
    expected_result = Column(Text)
    actual_result = Column(Text)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)
    
    project = relationship("Project", back_populates="bugs")
    module = relationship("ProjectModule", back_populates="bugs")
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_bugs")
    assignee = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_bugs")
    comments = relationship("BugComment", back_populates="bug")
    history = relationship("BugHistory", back_populates="bug")
    attachments = relationship("BugAttachment", back_populates="bug")

class BugComment(Base):
    __tablename__ = "bug_comments"
    
    id = Column(Integer, primary_key=True, index=True)
    bug_id = Column(Integer, ForeignKey("bugs.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bug = relationship("Bug", back_populates="comments")
    user = relationship("User", back_populates="bug_comments")

class BugHistory(Base):
    __tablename__ = "bug_history"
    
    id = Column(Integer, primary_key=True, index=True)
    bug_id = Column(Integer, ForeignKey("bugs.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(100), nullable=False)
    old_value = Column(Text)
    new_value = Column(Text)
    field_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bug = relationship("Bug", back_populates="history")
    user = relationship("User", back_populates="bug_history")

class BugAttachment(Base):
    __tablename__ = "bug_attachments"
    
    id = Column(Integer, primary_key=True, index=True)
    bug_id = Column(Integer, ForeignKey("bugs.id"), nullable=False)
    file_name = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    content_type = Column(String(100))
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bug = relationship("Bug", back_populates="attachments")
