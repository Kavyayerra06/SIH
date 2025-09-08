"""
Admin dashboard routes for Smart Civic Issue Reporting System
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc, and_, or_, case, extract
from datetime import datetime, date, timedelta

from app.database import get_db
from app.models import (
    CivicReport, User, IssueType, IssueCategory, Department,
    ReportStatusUpdate, ReportAssignment, Notification
)
from app.schemas import (
    DashboardStats, ReportFilter, PaginatedResponse, CivicReportSummary,
    AssignmentCreate, AssignmentResponse, UserResponse, DepartmentResponse,
    ReportTrend, CategoryStats, DepartmentWorkload, SystemSettingResponse,
    SystemSettingUpdate
)
from app.auth import get_current_admin_user, create_user_response

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_statistics(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get dashboard statistics for admin overview
    """
    # Total reports
    total_reports = db.query(func.count(CivicReport.id)).scalar()
    
    # Active reports (not resolved, rejected, or duplicate)
    active_reports = db.query(func.count(CivicReport.id)).filter(
        CivicReport.status.notin_(["resolved", "rejected", "duplicate"])
    ).scalar()
    
    # Resolved reports
    resolved_reports = db.query(func.count(CivicReport.id)).filter(
        CivicReport.status == "resolved"
    ).scalar()
    
    # High priority reports (priority >= 4)
    high_priority_reports = db.query(func.count(CivicReport.id)).filter(
        and_(
            CivicReport.priority_level >= 4,
            CivicReport.status.notin_(["resolved", "rejected", "duplicate"])
        )
    ).scalar()
    
    # Reports today
    today = datetime.now().date()
    reports_today = db.query(func.count(CivicReport.id)).filter(
        func.date(CivicReport.created_at) == today
    ).scalar()
    
    # Average resolution time (in days)
    avg_resolution_query = db.query(
        func.avg(
            func.extract('epoch', CivicReport.resolved_at - CivicReport.created_at) / 86400
        )
    ).filter(
        and_(
            CivicReport.status == "resolved",
            CivicReport.resolved_at.isnot(None)
        )
    )
    avg_resolution_time = avg_resolution_query.scalar()
    
    return DashboardStats(
        total_reports=total_reports or 0,
        active_reports=active_reports or 0,
        resolved_reports=resolved_reports or 0,
        high_priority_reports=high_priority_reports or 0,
        reports_today=reports_today or 0,
        average_resolution_time=float(avg_resolution_time) if avg_resolution_time else None
    )


@router.get("/reports", response_model=PaginatedResponse)
async def get_admin_reports(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[List[str]] = Query(None),
    priority_level: Optional[List[int]] = Query(None),
    issue_type_id: Optional[List[int]] = Query(None),
    category_id: Optional[List[int]] = Query(None),
    assigned_to: Optional[int] = Query(None),
    department: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get paginated reports for admin dashboard with advanced filtering
    """
    query = db.query(CivicReport).options(
        joinedload(CivicReport.user),
        joinedload(CivicReport.issue_type).joinedload(IssueType.category)
    )
    
    # Apply filters
    if status:
        query = query.filter(CivicReport.status.in_(status))
    
    if priority_level:
        query = query.filter(CivicReport.priority_level.in_(priority_level))
    
    if issue_type_id:
        query = query.filter(CivicReport.issue_type_id.in_(issue_type_id))
    
    if category_id:
        query = query.join(IssueType).filter(IssueType.category_id.in_(category_id))
    
    if assigned_to:
        query = query.join(ReportAssignment).filter(
            and_(
                ReportAssignment.assigned_to == assigned_to,
                ReportAssignment.is_active == True
            )
        )
    
    if department:
        query = query.join(ReportAssignment).filter(
            and_(
                ReportAssignment.department == department,
                ReportAssignment.is_active == True
            )
        )
    
    if date_from:
        query = query.filter(func.date(CivicReport.created_at) >= date_from)
    
    if date_to:
        query = query.filter(func.date(CivicReport.created_at) <= date_to)
    
    if search:
        search_filter = or_(
            CivicReport.title.ilike(f"%{search}%"),
            CivicReport.description.ilike(f"%{search}%"),
            CivicReport.location_address.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Apply sorting
    if hasattr(CivicReport, sort_by):
        if sort_order == "desc":
            query = query.order_by(desc(getattr(CivicReport, sort_by)))
        else:
            query = query.order_by(getattr(CivicReport, sort_by))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * size
    reports = query.offset(offset).limit(size).all()
    
    # Convert to summary format
    report_summaries = []
    for report in reports:
        summary = CivicReportSummary(
            id=report.id,
            title=report.title,
            status=report.status,
            priority_level=report.priority_level,
            upvotes=report.upvotes,
            created_at=report.created_at,
            issue_type_name=report.issue_type.name,
            category_name=report.issue_type.category.name,
            location_address=report.location_address
        )
        report_summaries.append(summary)
    
    return PaginatedResponse(
        items=report_summaries,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size
    )


@router.post("/reports/{report_id}/assign", response_model=AssignmentResponse)
async def assign_report(
    report_id: int,
    assignment_data: AssignmentCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Assign a report to a user or department
    """
    # Verify report exists
    report = db.query(CivicReport).filter(CivicReport.id == report_id).first()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Deactivate existing assignments
    db.query(ReportAssignment).filter(
        ReportAssignment.report_id == report_id
    ).update({"is_active": False})
    
    # Create new assignment
    db_assignment = ReportAssignment(
        report_id=report_id,
        assigned_to=assignment_data.assigned_to,
        assigned_by=current_user.id,
        department=assignment_data.department,
        deadline=assignment_data.deadline,
        is_active=True
    )
    
    db.add(db_assignment)
    
    # Update report status if it's still "reported"
    if report.status == "reported":
        report.status = "acknowledged"
        
        # Create status update
        status_update = ReportStatusUpdate(
            report_id=report_id,
            previous_status="reported",
            new_status="acknowledged",
            updated_by=current_user.id,
            notes=f"Report assigned to {assignment_data.department}"
        )
        db.add(status_update)
    
    db.commit()
    db.refresh(db_assignment)
    
    # Get assigned user if available
    assigned_user = None
    if assignment_data.assigned_to:
        assigned_user = db.query(User).filter(User.id == assignment_data.assigned_to).first()
    
    return AssignmentResponse(
        id=db_assignment.id,
        department=db_assignment.department,
        assigned_at=db_assignment.assigned_at,
        deadline=db_assignment.deadline,
        is_active=db_assignment.is_active,
        assigned_user=create_user_response(assigned_user) if assigned_user else None,
        assigned_by_user=create_user_response(current_user)
    )


@router.get("/users", response_model=PaginatedResponse)
async def get_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of users for admin management
    """
    query = db.query(User)
    
    # Apply filters
    if role:
        query = query.filter(User.role == role)
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    if search:
        search_filter = or_(
            User.username.ilike(f"%{search}%"),
            User.email.ilike(f"%{search}%"),
            User.first_name.ilike(f"%{search}%"),
            User.last_name.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Order by creation date
    query = query.order_by(desc(User.created_at))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * size
    users = query.offset(offset).limit(size).all()
    
    # Convert to response format
    user_responses = [create_user_response(user) for user in users]
    
    return PaginatedResponse(
        items=user_responses,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size
    )


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    new_role: str,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update a user's role (admin only)
    """
    if new_role not in ["citizen", "admin", "moderator"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Must be 'citizen', 'admin', or 'moderator'"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.role = new_role
    db.commit()
    
    return {"message": f"User role updated to {new_role}"}


@router.get("/analytics/trends", response_model=List[ReportTrend])
async def get_report_trends(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get report trends for the specified number of days
    """
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Get daily report counts
    trends = db.query(
        func.date(CivicReport.created_at).label("date"),
        func.count(CivicReport.id).label("count"),
        func.count(
            case([(CivicReport.status == "resolved", 1)])
        ).label("resolved_count")
    ).filter(
        func.date(CivicReport.created_at) >= start_date
    ).group_by(
        func.date(CivicReport.created_at)
    ).order_by(
        func.date(CivicReport.created_at)
    ).all()
    
    return [
        ReportTrend(
            date=trend.date,
            count=trend.count,
            resolved_count=trend.resolved_count
        )
        for trend in trends
    ]


@router.get("/analytics/categories", response_model=List[CategoryStats])
async def get_category_statistics(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get statistics by issue category
    """
    stats = db.query(
        IssueCategory.name.label("category_name"),
        func.count(CivicReport.id).label("total_reports"),
        func.count(
            case([(CivicReport.status == "resolved", 1)])
        ).label("resolved_reports"),
        func.avg(
            func.extract('epoch', CivicReport.resolved_at - CivicReport.created_at) / 86400
        ).label("avg_resolution_days")
    ).join(
        IssueType, IssueCategory.id == IssueType.category_id
    ).join(
        CivicReport, IssueType.id == CivicReport.issue_type_id
    ).group_by(
        IssueCategory.name
    ).order_by(
        desc("total_reports")
    ).all()
    
    category_stats = []
    for stat in stats:
        resolution_percentage = (
            (stat.resolved_reports / stat.total_reports * 100) 
            if stat.total_reports > 0 else 0
        )
        
        category_stats.append(CategoryStats(
            category_name=stat.category_name,
            total_reports=stat.total_reports,
            resolved_reports=stat.resolved_reports,
            resolution_percentage=round(resolution_percentage, 2),
            average_resolution_days=float(stat.avg_resolution_days) if stat.avg_resolution_days else None
        ))
    
    return category_stats


@router.get("/analytics/departments", response_model=List[DepartmentWorkload])
async def get_department_workload(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get workload statistics by department
    """
    workload = db.query(
        Department.name.label("department_name"),
        func.count(CivicReport.id).label("total_reports"),
        func.count(
            case([(CivicReport.status.notin_(["resolved", "rejected", "duplicate"]), 1)])
        ).label("active_reports"),
        func.count(
            case([(and_(
                ReportAssignment.deadline < func.current_date(),
                CivicReport.status.notin_(["resolved", "rejected", "duplicate"])
            ), 1)])
        ).label("overdue_reports"),
        func.avg(
            func.extract('epoch', CivicReport.resolved_at - CivicReport.created_at) / 86400
        ).label("avg_resolution_days")
    ).join(
        ReportAssignment, Department.name == ReportAssignment.department
    ).join(
        CivicReport, ReportAssignment.report_id == CivicReport.id
    ).filter(
        ReportAssignment.is_active == True
    ).group_by(
        Department.name
    ).order_by(
        desc("total_reports")
    ).all()
    
    return [
        DepartmentWorkload(
            department_name=dept.department_name,
            total_reports=dept.total_reports,
            active_reports=dept.active_reports,
            overdue_reports=dept.overdue_reports,
            average_resolution_days=float(dept.avg_resolution_days) if dept.avg_resolution_days else None
        )
        for dept in workload
    ]


@router.get("/departments", response_model=List[DepartmentResponse])
async def get_departments(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get list of all departments
    """
    departments = db.query(Department).filter(Department.is_active == True).all()
    
    return [
        DepartmentResponse(
            id=dept.id,
            name=dept.name,
            description=dept.description,
            contact_email=dept.contact_email,
            contact_phone=dept.contact_phone,
            head_official=dept.head_official
        )
        for dept in departments
    ]


@router.get("/notifications/send-bulk")
async def send_bulk_notification(
    title: str,
    message: str,
    user_role: Optional[str] = Query(None),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Send bulk notification to users (placeholder for actual implementation)
    """
    # This would typically integrate with a notification service
    # For now, it's a placeholder that returns the number of affected users
    
    query = db.query(User).filter(User.is_active == True)
    
    if user_role:
        query = query.filter(User.role == user_role)
    
    users_count = query.count()
    
    # In a real implementation, you would:
    # 1. Create notification records for each user
    # 2. Send email notifications
    # 3. Send push notifications
    # 4. Use a task queue (Celery) for background processing
    
    return {
        "message": f"Bulk notification sent to {users_count} users",
        "title": title,
        "content": message
    }
