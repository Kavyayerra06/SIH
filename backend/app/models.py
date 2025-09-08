"""
SQLAlchemy models for Smart Civic Issue Reporting System
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Date, Float, ForeignKey, ARRAY, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime
from typing import Optional, List

# Optional spatial database support
try:
    from geoalchemy2 import Geography
    HAS_SPATIAL_SUPPORT = True
except ImportError:
    # Fallback for environments without PostGIS/geoalchemy2
    HAS_SPATIAL_SUPPORT = False
    # Create a dummy Geography type for schema compatibility
    Geography = String(200)  # Fallback to text representation


class User(Base):
    """User model for citizens, admins, and moderators"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone_number = Column(String(15))
    role = Column(String(20), nullable=False, default="citizen")
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))

    # Relationships
    reports = relationship("CivicReport", back_populates="user")
    status_updates = relationship("ReportStatusUpdate", back_populates="updated_by_user")
    assignments = relationship("ReportAssignment", foreign_keys="ReportAssignment.assigned_to", back_populates="assigned_user")
    notifications = relationship("Notification", back_populates="user")
    comments = relationship("ReportComment", back_populates="user")
    votes = relationship("ReportVote", back_populates="user")

    __table_args__ = (
        CheckConstraint("role IN ('citizen', 'admin', 'moderator')", name="check_user_role"),
    )

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class IssueCategory(Base):
    """Issue categories for organizing different types of civic issues"""
    __tablename__ = "issue_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    icon_url = Column(String(255))
    color_code = Column(String(7))  # Hex color code
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    issue_types = relationship("IssueType", back_populates="category")


class IssueType(Base):
    """Specific types of issues within categories"""
    __tablename__ = "issue_types"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("issue_categories.id"))
    name = Column(String(100), nullable=False)
    description = Column(Text)
    priority_level = Column(Integer, default=3)  # 1=Low, 5=Critical
    estimated_resolution_days = Column(Integer)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    category = relationship("IssueCategory", back_populates="issue_types")
    reports = relationship("CivicReport", back_populates="issue_type")
    departments = relationship("IssueTypeDepartment", back_populates="issue_type")

    __table_args__ = (
        CheckConstraint("priority_level BETWEEN 1 AND 5", name="check_priority_level"),
    )


class Department(Base):
    """City departments responsible for different issue types"""
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    contact_email = Column(String(100))
    contact_phone = Column(String(15))
    head_official = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    issue_types = relationship("IssueTypeDepartment", back_populates="department")
    assignments = relationship("ReportAssignment", back_populates="department_obj")


class IssueTypeDepartment(Base):
    """Link issue types to responsible departments"""
    __tablename__ = "issue_type_departments"

    id = Column(Integer, primary_key=True, index=True)
    issue_type_id = Column(Integer, ForeignKey("issue_types.id"))
    department_id = Column(Integer, ForeignKey("departments.id"))
    is_primary = Column(Boolean, default=False)

    # Relationships
    issue_type = relationship("IssueType", back_populates="departments")
    department = relationship("Department", back_populates="issue_types")


class CivicReport(Base):
    """Main table for storing issue reports"""
    __tablename__ = "civic_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    issue_type_id = Column(Integer, ForeignKey("issue_types.id"))
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    # Location data - spatial or fallback text
    if HAS_SPATIAL_SUPPORT:
        location_point = Column(Geography(geometry_type='POINT', srid=4326))
    else:
        location_point = Column(String(200))  # Store as "latitude,longitude" string
    location_address = Column(Text)
    landmark = Column(String(255))
    photo_urls = Column(ARRAY(Text))
    voice_recording_url = Column(String(255))
    status = Column(String(30), default="reported")
    priority_level = Column(Integer, default=3)
    is_anonymous = Column(Boolean, default=False)
    upvotes = Column(Integer, default=0)
    downvotes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True))
    estimated_resolution_date = Column(Date)

    # Relationships
    user = relationship("User", back_populates="reports")
    issue_type = relationship("IssueType", back_populates="reports")
    status_updates = relationship("ReportStatusUpdate", back_populates="report")
    assignments = relationship("ReportAssignment", back_populates="report")
    notifications = relationship("Notification", back_populates="report")
    comments = relationship("ReportComment", back_populates="report")
    votes = relationship("ReportVote", back_populates="report")
    attachments = relationship("ReportAttachment", back_populates="report")

    __table_args__ = (
        CheckConstraint("status IN ('reported', 'acknowledged', 'in_progress', 'resolved', 'rejected', 'duplicate')", name="check_report_status"),
        CheckConstraint("priority_level BETWEEN 1 AND 5", name="check_report_priority"),
    )


class ReportStatusUpdate(Base):
    """Track all status changes for reports"""
    __tablename__ = "report_status_updates"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("civic_reports.id"))
    previous_status = Column(String(30))
    new_status = Column(String(30), nullable=False)
    updated_by = Column(Integer, ForeignKey("users.id"))
    notes = Column(Text)
    internal_notes = Column(Text)  # Only visible to admins
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    report = relationship("CivicReport", back_populates="status_updates")
    updated_by_user = relationship("User", back_populates="status_updates")


class ReportAssignment(Base):
    """Assign reports to specific departments/users"""
    __tablename__ = "report_assignments"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("civic_reports.id"))
    assigned_to = Column(Integer, ForeignKey("users.id"))
    assigned_by = Column(Integer, ForeignKey("users.id"))
    department = Column(String(100))
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    deadline = Column(Date)
    is_active = Column(Boolean, default=True)

    # Relationships
    report = relationship("CivicReport", back_populates="assignments")
    assigned_user = relationship("User", foreign_keys=[assigned_to], back_populates="assignments")
    assigned_by_user = relationship("User", foreign_keys=[assigned_by])
    department_obj = relationship("Department", back_populates="assignments")


class Notification(Base):
    """Notifications system"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    report_id = Column(Integer, ForeignKey("civic_reports.id"))
    type = Column(String(50), nullable=False)  # 'status_update', 'assignment', 'comment', 'reminder'
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    is_email_sent = Column(Boolean, default=False)
    is_push_sent = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    read_at = Column(DateTime(timezone=True))

    # Relationships
    user = relationship("User", back_populates="notifications")
    report = relationship("CivicReport", back_populates="notifications")


class ReportComment(Base):
    """Comments on reports for communication"""
    __tablename__ = "report_comments"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("civic_reports.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    comment = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False)  # Internal comments only visible to admins
    attachment_urls = Column(ARRAY(Text))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    report = relationship("CivicReport", back_populates="comments")
    user = relationship("User", back_populates="comments")


class ReportVote(Base):
    """Citizens can upvote/downvote reports"""
    __tablename__ = "report_votes"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("civic_reports.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    vote_type = Column(String(10), nullable=False)  # 'upvote', 'downvote'
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    report = relationship("CivicReport", back_populates="votes")
    user = relationship("User", back_populates="votes")

    __table_args__ = (
        CheckConstraint("vote_type IN ('upvote', 'downvote')", name="check_vote_type"),
    )


class ReportAttachment(Base):
    """File attachments for reports"""
    __tablename__ = "report_attachments"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("civic_reports.id"))
    file_name = Column(String(255), nullable=False)
    file_url = Column(String(500), nullable=False)
    file_type = Column(String(50))  # 'image', 'video', 'audio', 'document'
    file_size = Column(Integer)  # in bytes
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    report = relationship("CivicReport", back_populates="attachments")
    uploaded_by_user = relationship("User")


class SystemSetting(Base):
    """System settings and configurations"""
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=True, nullable=False)
    setting_value = Column(Text)
    description = Column(Text)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    updated_by_user = relationship("User")


class AuditLog(Base):
    """Audit log for tracking important system changes"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(50), nullable=False)
    record_id = Column(Integer, nullable=False)
    action = Column(String(20), nullable=False)  # 'INSERT', 'UPDATE', 'DELETE'
    old_values = Column(JSONB)
    new_values = Column(JSONB)
    changed_by = Column(Integer, ForeignKey("users.id"))
    changed_at = Column(DateTime(timezone=True), server_default=func.now())
    ip_address = Column(String(45))  # IPv6 compatible

    # Relationships
    changed_by_user = relationship("User")
