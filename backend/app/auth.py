"""
Authentication and security utilities for Smart Civic Issue Reporting System
"""
import os
from datetime import datetime, timedelta
from typing import Optional, Union
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import logging

# Optional dependencies - graceful fallback if not available
try:
    from jose import JWTError, jwt
    JWT_AVAILABLE = True
except ImportError:
    JWT_AVAILABLE = False
    logging.warning("python-jose not available - JWT functionality disabled")

try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    PASSLIB_AVAILABLE = True
except ImportError:
    PASSLIB_AVAILABLE = False
    logging.warning("passlib not available - password hashing disabled")

try:
    from decouple import config
except ImportError:
    # Fallback to environment variables
    def config(key, default=None, cast=None):
        value = os.getenv(key, default)
        if cast and value is not None:
            if cast == bool:
                return value.lower() in ('true', '1', 'yes', 'on')
            return cast(value)
        return value

from app.database import get_db
from app.models import User
from app.schemas import UserResponse

# Configuration
SECRET_KEY = config("SECRET_KEY", default="fallback-secret-key-change-in-production")
ALGORITHM = config("ALGORITHM", default="HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = config("ACCESS_TOKEN_EXPIRE_MINUTES", default=30, cast=int)

# JWT Security
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against its hash
    """
    if not PASSLIB_AVAILABLE:
        # Simple fallback - NOT secure for production
        logging.warning("Using insecure password verification - install passlib")
        return plain_password == hashed_password
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password for storage
    """
    if not PASSLIB_AVAILABLE:
        # Simple fallback - NOT secure for production
        logging.warning("Using insecure password hashing - install passlib")
        return f"plain:{password}"
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token
    """
    if not JWT_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="JWT functionality not available - install python-jose"
        )
    
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        return payload
    except JWTError as e:
        logging.error(f"JWT verification error: {e}")
        return None


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """
    Authenticate a user with username and password
    """
    user = db.query(User).filter(
        (User.username == username) | (User.email == username)
    ).first()
    
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    if not user.is_active:
        return None
    
    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Get the current authenticated user from JWT token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        payload = verify_token(token)
        if payload is None:
            raise credentials_exception
        
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Get the current active user
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


def get_current_admin_user(current_user: User = Depends(get_current_active_user)) -> User:
    """
    Get the current user if they are an admin
    """
    if current_user.role not in ["admin", "moderator"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


def get_current_admin_only(current_user: User = Depends(get_current_active_user)) -> User:
    """
    Get the current user if they are specifically an admin (not moderator)
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def check_user_permissions(current_user: User, target_user_id: int, allow_admin: bool = True) -> bool:
    """
    Check if the current user has permission to access target user's data
    """
    # Users can access their own data
    if current_user.id == target_user_id:
        return True
    
    # Admins and moderators can access other users' data if allowed
    if allow_admin and current_user.role in ["admin", "moderator"]:
        return True
    
    return False


def check_report_access(current_user: User, report_user_id: Optional[int], is_anonymous: bool = False) -> bool:
    """
    Check if the current user has access to view a report
    """
    # Public reports can be viewed by anyone
    if is_anonymous:
        return True
    
    # Report owner can view their own reports
    if report_user_id and current_user.id == report_user_id:
        return True
    
    # Admins and moderators can view all reports
    if current_user.role in ["admin", "moderator"]:
        return True
    
    return True  # For now, all reports are viewable by all users


class RoleChecker:
    """
    Dependency class to check user roles
    """
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_active_user)):
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(self.allowed_roles)}"
            )
        return current_user


# Predefined role checkers
require_admin = RoleChecker(["admin"])
require_admin_or_moderator = RoleChecker(["admin", "moderator"])
require_any_role = RoleChecker(["citizen", "admin", "moderator"])


def create_user_response(user: User) -> UserResponse:
    """
    Convert User model to UserResponse schema
    """
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        phone_number=user.phone_number,
        role=user.role,
        is_active=user.is_active,
        email_verified=user.email_verified,
        created_at=user.created_at,
        last_login=user.last_login
    )
