"""
Notifications management routes for Smart Civic Issue Reporting System
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, desc, func
from datetime import datetime

from app.database import get_db
from app.models import Notification, User, CivicReport
from app.schemas import (
    NotificationResponse, NotificationUpdate, PaginatedResponse,
    CivicReportSummary, UserResponse
)
from app.auth import get_current_active_user, create_user_response

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/", response_model=PaginatedResponse)
async def get_user_notifications(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    is_read: Optional[bool] = Query(None),
    notification_type: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get paginated notifications for the current user
    """
    query = db.query(Notification).options(
        joinedload(Notification.report)
    ).filter(Notification.user_id == current_user.id)
    
    # Apply filters
    if is_read is not None:
        query = query.filter(Notification.is_read == is_read)
    
    if notification_type:
        query = query.filter(Notification.type == notification_type)
    
    # Order by creation date (newest first)
    query = query.order_by(desc(Notification.created_at))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * size
    notifications = query.offset(offset).limit(size).all()
    
    # Convert to response format
    notification_responses = []
    for notification in notifications:
        # Create report summary if report exists
        report_summary = None
        if notification.report:
            report_summary = CivicReportSummary(
                id=notification.report.id,
                title=notification.report.title,
                status=notification.report.status,
                priority_level=notification.report.priority_level,
                upvotes=notification.report.upvotes,
                created_at=notification.report.created_at,
                issue_type_name=notification.report.issue_type.name if notification.report.issue_type else "",
                category_name=notification.report.issue_type.category.name if notification.report.issue_type and notification.report.issue_type.category else "",
                location_address=notification.report.location_address
            )
        
        notification_response = NotificationResponse(
            id=notification.id,
            type=notification.type,
            title=notification.title,
            message=notification.message,
            is_read=notification.is_read,
            created_at=notification.created_at,
            read_at=notification.read_at,
            report=report_summary
        )
        notification_responses.append(notification_response)
    
    return PaginatedResponse(
        items=notification_responses,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size
    )


@router.get("/unread-count", response_model=dict)
async def get_unread_notifications_count(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get count of unread notifications for the current user
    """
    unread_count = db.query(func.count(Notification.id)).filter(
        and_(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        )
    ).scalar()
    
    return {"unread_count": unread_count or 0}


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification_by_id(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific notification by ID
    """
    notification = db.query(Notification).options(
        joinedload(Notification.report)
    ).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    # Create report summary if report exists
    report_summary = None
    if notification.report:
        report_summary = CivicReportSummary(
            id=notification.report.id,
            title=notification.report.title,
            status=notification.report.status,
            priority_level=notification.report.priority_level,
            upvotes=notification.report.upvotes,
            created_at=notification.report.created_at,
            issue_type_name=notification.report.issue_type.name if notification.report.issue_type else "",
            category_name=notification.report.issue_type.category.name if notification.report.issue_type and notification.report.issue_type.category else "",
            location_address=notification.report.location_address
        )
    
    return NotificationResponse(
        id=notification.id,
        type=notification.type,
        title=notification.title,
        message=notification.message,
        is_read=notification.is_read,
        created_at=notification.created_at,
        read_at=notification.read_at,
        report=report_summary
    )


@router.put("/{notification_id}", response_model=NotificationResponse)
async def update_notification(
    notification_id: int,
    notification_update: NotificationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update notification (mark as read/unread)
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    # Update notification
    notification.is_read = notification_update.is_read
    
    if notification_update.is_read and not notification.read_at:
        notification.read_at = datetime.utcnow()
    elif not notification_update.is_read:
        notification.read_at = None
    
    db.commit()
    db.refresh(notification)
    
    return await get_notification_by_id(notification_id, current_user, db)


@router.put("/mark-all-read")
async def mark_all_notifications_read(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Mark all notifications as read for the current user
    """
    updated_count = db.query(Notification).filter(
        and_(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        )
    ).update({
        "is_read": True,
        "read_at": datetime.utcnow()
    })
    
    db.commit()
    
    return {"message": f"Marked {updated_count} notifications as read"}


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a specific notification
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted successfully"}


@router.delete("/")
async def delete_all_notifications(
    is_read_only: bool = Query(False, description="Delete only read notifications"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete all notifications for the current user
    """
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    
    if is_read_only:
        query = query.filter(Notification.is_read == True)
    
    deleted_count = query.count()
    query.delete()
    db.commit()
    
    message = f"Deleted {deleted_count} "
    message += "read notifications" if is_read_only else "notifications"
    
    return {"message": message}


@router.get("/recent", response_model=List[NotificationResponse])
async def get_recent_notifications(
    limit: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get recent notifications for the current user (for quick display)
    """
    notifications = db.query(Notification).options(
        joinedload(Notification.report)
    ).filter(
        Notification.user_id == current_user.id
    ).order_by(
        desc(Notification.created_at)
    ).limit(limit).all()
    
    # Convert to response format
    notification_responses = []
    for notification in notifications:
        # Create report summary if report exists
        report_summary = None
        if notification.report:
            report_summary = CivicReportSummary(
                id=notification.report.id,
                title=notification.report.title,
                status=notification.report.status,
                priority_level=notification.report.priority_level,
                upvotes=notification.report.upvotes,
                created_at=notification.report.created_at,
                issue_type_name=notification.report.issue_type.name if notification.report.issue_type else "",
                category_name=notification.report.issue_type.category.name if notification.report.issue_type and notification.report.issue_type.category else "",
                location_address=notification.report.location_address
            )
        
        notification_response = NotificationResponse(
            id=notification.id,
            type=notification.type,
            title=notification.title,
            message=notification.message,
            is_read=notification.is_read,
            created_at=notification.created_at,
            read_at=notification.read_at,
            report=report_summary
        )
        notification_responses.append(notification_response)
    
    return notification_responses


# Utility functions for creating notifications (used by other modules)
async def create_notification(
    db: Session,
    user_id: int,
    notification_type: str,
    title: str,
    message: str,
    report_id: Optional[int] = None
) -> Notification:
    """
    Create a new notification
    """
    notification = Notification(
        user_id=user_id,
        report_id=report_id,
        type=notification_type,
        title=title,
        message=message
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    return notification


async def create_status_update_notification(
    db: Session,
    report: CivicReport,
    new_status: str,
    updated_by_user: User
) -> Optional[Notification]:
    """
    Create notification for report status update
    """
    if not report.user_id or report.user_id == updated_by_user.id:
        return None
    
    title = "Report Status Updated"
    message = f'Your report "{report.title}" has been {new_status.replace("_", " ")}'
    
    return await create_notification(
        db=db,
        user_id=report.user_id,
        notification_type="status_update",
        title=title,
        message=message,
        report_id=report.id
    )


async def create_assignment_notification(
    db: Session,
    report: CivicReport,
    assigned_to_user_id: int,
    department: str
) -> Notification:
    """
    Create notification for report assignment
    """
    title = "New Report Assignment"
    message = f'You have been assigned a new report: "{report.title}" in {department}'
    
    return await create_notification(
        db=db,
        user_id=assigned_to_user_id,
        notification_type="assignment",
        title=title,
        message=message,
        report_id=report.id
    )


async def create_comment_notification(
    db: Session,
    report: CivicReport,
    commenter: User,
    comment_text: str
) -> Optional[Notification]:
    """
    Create notification for new comment on report
    """
    if not report.user_id or report.user_id == commenter.id:
        return None
    
    title = "New Comment on Your Report"
    message = f'{commenter.first_name} {commenter.last_name} commented on your report: "{report.title}"'
    
    return await create_notification(
        db=db,
        user_id=report.user_id,
        notification_type="comment",
        title=title,
        message=message,
        report_id=report.id
    )
