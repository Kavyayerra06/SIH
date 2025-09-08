"""
Pydantic schemas for request/response validation in Smart Civic Issue Reporting System
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum


# Enums for validation
class UserRole(str, Enum):
    citizen = "citizen"
    admin = "admin"
    moderator = "moderator"


class ReportStatus(str, Enum):
    reported = "reported"
    acknowledged = "acknowledged"
    in_progress = "in_progress"
    resolved = "resolved"
    rejected = "rejected"
    duplicate = "duplicate"


class VoteType(str, Enum):
    upvote = "upvote"
    downvote = "downvote"


class NotificationType(str, Enum):
    status_update = "status_update"
    assignment = "assignment"
    comment = "comment"
    reminder = "reminder"


# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True


# User schemas
class UserBase(BaseSchema):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    phone_number: Optional[str] = Field(None, max_length=15)
    role: UserRole = UserRole.citizen


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)

    @validator("password")
    def validate_password(cls, v):
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        return v


class UserUpdate(BaseSchema):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    phone_number: Optional[str] = Field(None, max_length=15)


class UserResponse(UserBase):
    id: int
    is_active: bool
    email_verified: bool
    created_at: datetime
    last_login: Optional[datetime]


class UserLogin(BaseSchema):
    username: str
    password: str


class Token(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


# Location schema
class LocationCreate(BaseSchema):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    landmark: Optional[str] = None


# Issue Type and Category schemas
class IssueCategoryResponse(BaseSchema):
    id: int
    name: str
    description: Optional[str]
    icon_url: Optional[str]
    color_code: Optional[str]
    is_active: bool


class IssueTypeResponse(BaseSchema):
    id: int
    name: str
    description: Optional[str]
    priority_level: int
    estimated_resolution_days: Optional[int]
    is_active: bool
    category: IssueCategoryResponse


# Department schemas
class DepartmentResponse(BaseSchema):
    id: int
    name: str
    description: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]
    head_official: Optional[str]


# Civic Report schemas
class CivicReportCreate(BaseSchema):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    issue_type_id: int
    location: LocationCreate
    is_anonymous: bool = False
    photo_urls: Optional[List[str]] = []
    voice_recording_url: Optional[str] = None


class CivicReportUpdate(BaseSchema):
    title: Optional[str] = Field(None, min_length=5, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    status: Optional[ReportStatus] = None
    priority_level: Optional[int] = Field(None, ge=1, le=5)


class CivicReportResponse(BaseSchema):
    id: int
    title: str
    description: str
    status: ReportStatus
    priority_level: int
    upvotes: int
    downvotes: int
    is_anonymous: bool
    location_address: Optional[str]
    landmark: Optional[str]
    photo_urls: Optional[List[str]]
    voice_recording_url: Optional[str]
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    estimated_resolution_date: Optional[date]
    
    # Related objects
    user: Optional[UserResponse]
    issue_type: IssueTypeResponse


class CivicReportSummary(BaseSchema):
    id: int
    title: str
    status: ReportStatus
    priority_level: int
    upvotes: int
    created_at: datetime
    issue_type_name: str
    category_name: str
    location_address: Optional[str]


# Status Update schemas
class StatusUpdateCreate(BaseSchema):
    new_status: ReportStatus
    notes: Optional[str] = None
    internal_notes: Optional[str] = None


class StatusUpdateResponse(BaseSchema):
    id: int
    previous_status: Optional[ReportStatus]
    new_status: ReportStatus
    notes: Optional[str]
    created_at: datetime
    updated_by_user: Optional[UserResponse]


# Assignment schemas
class AssignmentCreate(BaseSchema):
    assigned_to: Optional[int] = None
    department: str
    deadline: Optional[date] = None


class AssignmentResponse(BaseSchema):
    id: int
    department: str
    assigned_at: datetime
    deadline: Optional[date]
    is_active: bool
    assigned_user: Optional[UserResponse]
    assigned_by_user: Optional[UserResponse]


# Comment schemas
class CommentCreate(BaseSchema):
    comment: str = Field(..., min_length=1)
    is_internal: bool = False
    attachment_urls: Optional[List[str]] = []


class CommentResponse(BaseSchema):
    id: int
    comment: str
    is_internal: bool
    attachment_urls: Optional[List[str]]
    created_at: datetime
    user: UserResponse


# Vote schemas
class VoteCreate(BaseSchema):
    vote_type: VoteType


class VoteResponse(BaseSchema):
    id: int
    vote_type: VoteType
    created_at: datetime
    user: UserResponse


# Notification schemas
class NotificationResponse(BaseSchema):
    id: int
    type: NotificationType
    title: str
    message: str
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime]
    report: Optional[CivicReportSummary]


class NotificationUpdate(BaseSchema):
    is_read: bool = True


# Admin Dashboard schemas
class DashboardStats(BaseSchema):
    total_reports: int
    active_reports: int
    resolved_reports: int
    high_priority_reports: int
    reports_today: int
    average_resolution_time: Optional[float]


class ReportFilter(BaseSchema):
    status: Optional[List[ReportStatus]] = None
    priority_level: Optional[List[int]] = None
    issue_type_id: Optional[List[int]] = None
    category_id: Optional[List[int]] = None
    assigned_to: Optional[int] = None
    department: Optional[str] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    location_bounds: Optional[Dict[str, float]] = None
    search_query: Optional[str] = None


class PaginatedResponse(BaseSchema):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int


# File upload schemas
class FileUploadResponse(BaseSchema):
    filename: str
    file_url: str
    file_type: str
    file_size: int


# Error schemas
class ErrorResponse(BaseSchema):
    detail: str
    error_code: Optional[str] = None


class ValidationErrorResponse(BaseSchema):
    detail: List[Dict[str, Any]]


# Analytics schemas
class ReportTrend(BaseSchema):
    date: date
    count: int
    resolved_count: int


class CategoryStats(BaseSchema):
    category_name: str
    total_reports: int
    resolved_reports: int
    resolution_percentage: float
    average_resolution_days: Optional[float]


class DepartmentWorkload(BaseSchema):
    department_name: str
    total_reports: int
    active_reports: int
    overdue_reports: int
    average_resolution_days: Optional[float]


# Geographic schemas
class LocationBounds(BaseSchema):
    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float


class ReportCluster(BaseSchema):
    latitude: float
    longitude: float
    report_count: int
    primary_category: str
    average_priority: float


# System settings schemas
class SystemSettingResponse(BaseSchema):
    setting_key: str
    setting_value: str
    description: Optional[str]


class SystemSettingUpdate(BaseSchema):
    setting_value: str
