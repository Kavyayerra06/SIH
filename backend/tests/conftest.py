"""
Test configuration and fixtures for Smart Civic Issue Reporting System
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from decouple import config

from app.database import Base, get_db
from app.models import User, IssueCategory, IssueType, CivicReport
from app.auth import get_password_hash
from main import app

# Test database URL
TEST_DATABASE_URL = config("TEST_DATABASE_URL", default="postgresql://test:test@localhost:5432/civic_test")

# Create test engine
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def client():
    """Create test client"""
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="function")
def db():
    """Create test database session"""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Drop tables after test
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_user(db):
    """Create test user"""
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash=get_password_hash("testpass123"),
        first_name="Test",
        last_name="User",
        role="citizen"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_admin(db):
    """Create test admin user"""
    admin = User(
        username="testadmin",
        email="admin@example.com",
        password_hash=get_password_hash("adminpass123"),
        first_name="Test",
        last_name="Admin",
        role="admin"
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture
def test_category(db):
    """Create test issue category"""
    category = IssueCategory(
        name="Test Category",
        description="Test category description",
        color_code="#FF0000"
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@pytest.fixture
def test_issue_type(db, test_category):
    """Create test issue type"""
    issue_type = IssueType(
        category_id=test_category.id,
        name="Test Issue",
        description="Test issue description",
        priority_level=3,
        estimated_resolution_days=7
    )
    db.add(issue_type)
    db.commit()
    db.refresh(issue_type)
    return issue_type


@pytest.fixture
def test_report(db, test_user, test_issue_type):
    """Create test civic report"""
    report = CivicReport(
        user_id=test_user.id,
        issue_type_id=test_issue_type.id,
        title="Test Report",
        description="Test report description",
        location_address="123 Test Street",
        status="reported",
        priority_level=3
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for test user"""
    response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass123"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client, test_admin):
    """Get authentication headers for admin user"""
    response = client.post("/api/v1/auth/login", json={
        "username": "testadmin",
        "password": "adminpass123"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
