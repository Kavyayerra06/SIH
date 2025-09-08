"""
Issue types and categories routes for Smart Civic Issue Reporting System
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import IssueType, IssueCategory, Department, IssueTypeDepartment
from app.schemas import (
    IssueTypeResponse, IssueCategoryResponse, DepartmentResponse
)
from app.auth import get_current_active_user

router = APIRouter(prefix="/issue-types", tags=["Issue Types & Categories"])


@router.get("/categories", response_model=List[IssueCategoryResponse])
async def get_issue_categories(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all active issue categories
    """
    categories = db.query(IssueCategory).filter(
        IssueCategory.is_active == True
    ).order_by(IssueCategory.name).all()
    
    return [
        IssueCategoryResponse(
            id=category.id,
            name=category.name,
            description=category.description,
            icon_url=category.icon_url,
            color_code=category.color_code,
            is_active=category.is_active
        )
        for category in categories
    ]


@router.get("/categories/{category_id}", response_model=IssueCategoryResponse)
async def get_category_by_id(
    category_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific issue category by ID
    """
    category = db.query(IssueCategory).filter(
        IssueCategory.id == category_id,
        IssueCategory.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue category not found"
        )
    
    return IssueCategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        icon_url=category.icon_url,
        color_code=category.color_code,
        is_active=category.is_active
    )


@router.get("/", response_model=List[IssueTypeResponse])
async def get_issue_types(
    category_id: int = None,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all active issue types, optionally filtered by category
    """
    query = db.query(IssueType).options(
        joinedload(IssueType.category)
    ).filter(IssueType.is_active == True)
    
    if category_id:
        query = query.filter(IssueType.category_id == category_id)
    
    issue_types = query.order_by(IssueType.name).all()
    
    return [
        IssueTypeResponse(
            id=issue_type.id,
            name=issue_type.name,
            description=issue_type.description,
            priority_level=issue_type.priority_level,
            estimated_resolution_days=issue_type.estimated_resolution_days,
            is_active=issue_type.is_active,
            category=IssueCategoryResponse(
                id=issue_type.category.id,
                name=issue_type.category.name,
                description=issue_type.category.description,
                icon_url=issue_type.category.icon_url,
                color_code=issue_type.category.color_code,
                is_active=issue_type.category.is_active
            )
        )
        for issue_type in issue_types
    ]


@router.get("/{issue_type_id}", response_model=IssueTypeResponse)
async def get_issue_type_by_id(
    issue_type_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific issue type by ID
    """
    issue_type = db.query(IssueType).options(
        joinedload(IssueType.category)
    ).filter(
        IssueType.id == issue_type_id,
        IssueType.is_active == True
    ).first()
    
    if not issue_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue type not found"
        )
    
    return IssueTypeResponse(
        id=issue_type.id,
        name=issue_type.name,
        description=issue_type.description,
        priority_level=issue_type.priority_level,
        estimated_resolution_days=issue_type.estimated_resolution_days,
        is_active=issue_type.is_active,
        category=IssueCategoryResponse(
            id=issue_type.category.id,
            name=issue_type.category.name,
            description=issue_type.category.description,
            icon_url=issue_type.category.icon_url,
            color_code=issue_type.category.color_code,
            is_active=issue_type.category.is_active
        )
    )


@router.get("/categories/{category_id}/types", response_model=List[IssueTypeResponse])
async def get_issue_types_by_category(
    category_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all issue types for a specific category
    """
    # Verify category exists
    category = db.query(IssueCategory).filter(
        IssueCategory.id == category_id,
        IssueCategory.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue category not found"
        )
    
    issue_types = db.query(IssueType).options(
        joinedload(IssueType.category)
    ).filter(
        IssueType.category_id == category_id,
        IssueType.is_active == True
    ).order_by(IssueType.name).all()
    
    return [
        IssueTypeResponse(
            id=issue_type.id,
            name=issue_type.name,
            description=issue_type.description,
            priority_level=issue_type.priority_level,
            estimated_resolution_days=issue_type.estimated_resolution_days,
            is_active=issue_type.is_active,
            category=IssueCategoryResponse(
                id=issue_type.category.id,
                name=issue_type.category.name,
                description=issue_type.category.description,
                icon_url=issue_type.category.icon_url,
                color_code=issue_type.category.color_code,
                is_active=issue_type.category.is_active
            )
        )
        for issue_type in issue_types
    ]


@router.get("/{issue_type_id}/departments", response_model=List[DepartmentResponse])
async def get_departments_for_issue_type(
    issue_type_id: int,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get departments responsible for a specific issue type
    """
    # Verify issue type exists
    issue_type = db.query(IssueType).filter(
        IssueType.id == issue_type_id,
        IssueType.is_active == True
    ).first()
    
    if not issue_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue type not found"
        )
    
    # Get departments linked to this issue type
    departments = db.query(Department).join(
        IssueTypeDepartment,
        Department.id == IssueTypeDepartment.department_id
    ).filter(
        IssueTypeDepartment.issue_type_id == issue_type_id,
        Department.is_active == True
    ).order_by(
        IssueTypeDepartment.is_primary.desc(),  # Primary departments first
        Department.name
    ).all()
    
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
