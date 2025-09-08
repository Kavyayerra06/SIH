"""
Civic reports management routes for Smart Civic Issue Reporting System
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc, asc, Float, String
from datetime import datetime, date

# Optional spatial database support
try:
    from geoalchemy2 import functions as geo_func
    HAS_SPATIAL_SUPPORT = True
except ImportError:
    HAS_SPATIAL_SUPPORT = False
    # Fallback for spatial functions
    class DummyGeoFunc:
        @staticmethod
        def ST_Distance(a, b):
            return func.abs(func.cast(a, Float) - func.cast(b, Float))
        
        @staticmethod  
        def ST_MakePoint(lon, lat):
            return func.concat(func.cast(lat, String), ',', func.cast(lon, String))
            
    geo_func = DummyGeoFunc()

from app.database import get_db
from app.models import (
    CivicReport, User, IssueType, IssueCategory, 
    ReportStatusUpdate, ReportAssignment, ReportComment, ReportVote
)
from app.schemas import (
    CivicReportCreate, CivicReportResponse, CivicReportUpdate, CivicReportSummary,
    StatusUpdateCreate, StatusUpdateResponse, AssignmentCreate, AssignmentResponse,
    CommentCreate, CommentResponse, VoteCreate, VoteResponse,
    ReportFilter, PaginatedResponse, FileUploadResponse,
    UserResponse, IssueTypeResponse, IssueCategoryResponse
)
from app.auth import get_current_active_user, get_current_admin_user, create_user_response
from app.file_handler import upload_images, upload_single_file

router = APIRouter(prefix="/reports", tags=["Civic Reports"])


@router.post("/", response_model=CivicReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    report_data: CivicReportCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Submit a new civic issue report
    """
    # Verify issue type exists
    issue_type = db.query(IssueType).filter(
        IssueType.id == report_data.issue_type_id,
        IssueType.is_active == True
    ).first()
    
    if not issue_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid issue type"
        )
    
    # Create location point from coordinates
    location_point = None
    if report_data.location.latitude and report_data.location.longitude:
        location_point = f"POINT({report_data.location.longitude} {report_data.location.latitude})"
    
    # Create new report
    db_report = CivicReport(
        user_id=None if report_data.is_anonymous else current_user.id,
        issue_type_id=report_data.issue_type_id,
        title=report_data.title,
        description=report_data.description,
        location_point=location_point,
        location_address=report_data.location.address,
        landmark=report_data.location.landmark,
        photo_urls=report_data.photo_urls,
        voice_recording_url=report_data.voice_recording_url,
        is_anonymous=report_data.is_anonymous,
        priority_level=issue_type.priority_level,
        status="reported"
    )
    
    # Set estimated resolution date
    if issue_type.estimated_resolution_days:
        from datetime import timedelta
        db_report.estimated_resolution_date = (
            datetime.now().date() + timedelta(days=issue_type.estimated_resolution_days)
        )
    
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    # Create initial status update
    status_update = ReportStatusUpdate(
        report_id=db_report.id,
        new_status="reported",
        updated_by=current_user.id,
        notes="Initial report submission"
    )
    db.add(status_update)
    db.commit()
    
    return await get_report_by_id(db_report.id, current_user, db)


@router.get("/", response_model=PaginatedResponse)
async def get_reports(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[List[str]] = Query(None),
    priority_level: Optional[List[int]] = Query(None),
    issue_type_id: Optional[List[int]] = Query(None),
    category_id: Optional[List[int]] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at", regex="^(created_at|updated_at|priority_level|upvotes)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of civic reports with filtering and sorting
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
    
    if search:
        search_filter = or_(
            CivicReport.title.ilike(f"%{search}%"),
            CivicReport.description.ilike(f"%{search}%"),
            CivicReport.location_address.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Apply sorting
    if sort_order == "desc":
        query = query.order_by(desc(getattr(CivicReport, sort_by)))
    else:
        query = query.order_by(asc(getattr(CivicReport, sort_by)))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * size
    reports = query.offset(offset).limit(size).all()
    
    # Convert to response format
    report_responses = []
    for report in reports:
        report_response = await _convert_to_report_response(report, current_user)
        report_responses.append(report_response)
    
    return PaginatedResponse(
        items=report_responses,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size
    )


@router.get("/{report_id}", response_model=CivicReportResponse)
async def get_report_by_id(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific civic report by ID
    """
    report = db.query(CivicReport).options(
        joinedload(CivicReport.user),
        joinedload(CivicReport.issue_type).joinedload(IssueType.category)
    ).filter(CivicReport.id == report_id).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return await _convert_to_report_response(report, current_user)


@router.put("/{report_id}", response_model=CivicReportResponse)
async def update_report(
    report_id: int,
    report_update: CivicReportUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a civic report (only by owner or admin)
    """
    report = db.query(CivicReport).filter(CivicReport.id == report_id).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Check permissions
    if (report.user_id != current_user.id and 
        current_user.role not in ["admin", "moderator"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this report"
        )
    
    # Update report fields
    update_data = report_update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        if field == "status" and current_user.role in ["admin", "moderator"]:
            # Create status update record
            status_update = ReportStatusUpdate(
                report_id=report.id,
                previous_status=report.status,
                new_status=value,
                updated_by=current_user.id,
                notes=f"Status updated by {current_user.role}"
            )
            db.add(status_update)
            
            # Set resolved_at if status is resolved
            if value == "resolved":
                report.resolved_at = datetime.utcnow()
        
        setattr(report, field, value)
    
    db.commit()
    db.refresh(report)
    
    return await get_report_by_id(report_id, current_user, db)


@router.delete("/{report_id}")
async def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a civic report (only by owner or admin)
    """
    report = db.query(CivicReport).filter(CivicReport.id == report_id).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Check permissions
    if (report.user_id != current_user.id and 
        current_user.role not in ["admin", "moderator"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this report"
        )
    
    db.delete(report)
    db.commit()
    
    return {"message": "Report deleted successfully"}


@router.post("/{report_id}/status", response_model=StatusUpdateResponse)
async def update_report_status(
    report_id: int,
    status_update: StatusUpdateCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update report status (admin/moderator only)
    """
    report = db.query(CivicReport).filter(CivicReport.id == report_id).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Create status update record
    db_status_update = ReportStatusUpdate(
        report_id=report.id,
        previous_status=report.status,
        new_status=status_update.new_status,
        updated_by=current_user.id,
        notes=status_update.notes,
        internal_notes=status_update.internal_notes
    )
    
    # Update report status
    report.status = status_update.new_status
    
    # Set resolved_at if status is resolved
    if status_update.new_status == "resolved":
        report.resolved_at = datetime.utcnow()
    
    db.add(db_status_update)
    db.commit()
    db.refresh(db_status_update)
    
    return StatusUpdateResponse(
        id=db_status_update.id,
        previous_status=db_status_update.previous_status,
        new_status=db_status_update.new_status,
        notes=db_status_update.notes,
        created_at=db_status_update.created_at,
        updated_by_user=create_user_response(current_user)
    )


@router.get("/{report_id}/status-history", response_model=List[StatusUpdateResponse])
async def get_report_status_history(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get status update history for a report
    """
    report = db.query(CivicReport).filter(CivicReport.id == report_id).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    status_updates = db.query(ReportStatusUpdate).options(
        joinedload(ReportStatusUpdate.updated_by_user)
    ).filter(ReportStatusUpdate.report_id == report_id).order_by(
        ReportStatusUpdate.created_at
    ).all()
    
    return [
        StatusUpdateResponse(
            id=update.id,
            previous_status=update.previous_status,
            new_status=update.new_status,
            notes=update.notes,
            created_at=update.created_at,
            updated_by_user=create_user_response(update.updated_by_user) if update.updated_by_user else None
        )
        for update in status_updates
    ]


@router.post("/{report_id}/vote", response_model=VoteResponse)
async def vote_on_report(
    report_id: int,
    vote_data: VoteCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Vote (upvote/downvote) on a report
    """
    report = db.query(CivicReport).filter(CivicReport.id == report_id).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Check if user already voted
    existing_vote = db.query(ReportVote).filter(
        ReportVote.report_id == report_id,
        ReportVote.user_id == current_user.id
    ).first()
    
    if existing_vote:
        # Update existing vote
        existing_vote.vote_type = vote_data.vote_type
        db.commit()
        vote_response = existing_vote
    else:
        # Create new vote
        new_vote = ReportVote(
            report_id=report_id,
            user_id=current_user.id,
            vote_type=vote_data.vote_type
        )
        db.add(new_vote)
        db.commit()
        db.refresh(new_vote)
        vote_response = new_vote
    
    return VoteResponse(
        id=vote_response.id,
        vote_type=vote_response.vote_type,
        created_at=vote_response.created_at,
        user=create_user_response(current_user)
    )


@router.delete("/{report_id}/vote")
async def remove_vote(
    report_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Remove vote from a report
    """
    vote = db.query(ReportVote).filter(
        ReportVote.report_id == report_id,
        ReportVote.user_id == current_user.id
    ).first()
    
    if not vote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote not found"
        )
    
    db.delete(vote)
    db.commit()
    
    return {"message": "Vote removed successfully"}


@router.post("/upload-photos", response_model=List[FileUploadResponse])
async def upload_report_photos(
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """
    Upload photos for a report
    """
    if len(files) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 5 photos allowed per upload"
        )
    
    uploaded_files = await upload_images(files)
    
    return [
        FileUploadResponse(
            filename=file_info["filename"],
            file_url=file_info["file_url"],
            file_type=file_info["file_type"],
            file_size=file_info["file_size"]
        )
        for file_info in uploaded_files
    ]


@router.post("/upload-audio", response_model=FileUploadResponse)
async def upload_voice_recording(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """
    Upload voice recording for a report
    """
    # Validate audio file
    if not file.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only audio files are allowed"
        )
    
    file_info = await upload_single_file(file)
    
    return FileUploadResponse(
        filename=file_info["filename"],
        file_url=file_info["file_url"],
        file_type=file_info["file_type"],
        file_size=file_info["file_size"]
    )


async def _convert_to_report_response(report: CivicReport, current_user: User) -> CivicReportResponse:
    """
    Helper function to convert CivicReport model to response schema
    """
    # Get coordinates from location_point
    latitude = longitude = None
    if report.location_point:
        # Extract coordinates from PostGIS POINT
        # This is a simplified extraction - in production, use proper geometric functions
        pass
    
    return CivicReportResponse(
        id=report.id,
        title=report.title,
        description=report.description,
        status=report.status,
        priority_level=report.priority_level,
        upvotes=report.upvotes,
        downvotes=report.downvotes,
        is_anonymous=report.is_anonymous,
        location_address=report.location_address,
        landmark=report.landmark,
        photo_urls=report.photo_urls or [],
        voice_recording_url=report.voice_recording_url,
        created_at=report.created_at,
        updated_at=report.updated_at,
        resolved_at=report.resolved_at,
        estimated_resolution_date=report.estimated_resolution_date,
        user=create_user_response(report.user) if report.user and not report.is_anonymous else None,
        issue_type=IssueTypeResponse(
            id=report.issue_type.id,
            name=report.issue_type.name,
            description=report.issue_type.description,
            priority_level=report.issue_type.priority_level,
            estimated_resolution_days=report.issue_type.estimated_resolution_days,
            is_active=report.issue_type.is_active,
            category=IssueCategoryResponse(
                id=report.issue_type.category.id,
                name=report.issue_type.category.name,
                description=report.issue_type.category.description,
                icon_url=report.issue_type.category.icon_url,
                color_code=report.issue_type.category.color_code,
                is_active=report.issue_type.category.is_active
            )
        )
    )
