import pytest
import os
import tempfile
import sys
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.db.session import get_db
from app.models.main import Base
from app.core.config import settings

# Test database
TEST_DATABASE_URL = "sqlite:///./test_omr.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def test_db():
    """Create test database and tables"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    # Clean up test database file
    if os.path.exists("test_omr.db"):
        os.remove("test_omr.db")

@pytest.fixture
def db_session(test_db):
    """Create a fresh database session for each test"""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session):
    """Create test client with overridden database dependency"""
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.fixture
def test_teacher():
    """Create test teacher data"""
    return {
        "teacher_uid": "test_teacher_001",
        "name": "Test Teacher",
        "email": "test@school.edu.vn",
        "password": "testpassword123"
    }

@pytest.fixture
def test_class():
    """Create test class data"""
    return {
        "name": "10A1",
        "grade": "10",
        "academic_year": "2023-2024"
    }

@pytest.fixture
def test_student():
    """Create test student data"""
    return {
        "student_uid": "student_001",
        "name": "Nguyen Van A",
        "student_code": "HS001",
        "email": "student001@school.edu.vn"
    }

@pytest.fixture
def sample_image():
    """Create a sample test image for OMR processing"""
    import cv2
    import numpy as np
    
    # Create a simple test image with bubbles
    image = np.ones((800, 600, 3), dtype=np.uint8) * 255  # White background
    
    # Add some test bubbles
    for i in range(1, 6):  # 5 questions
        for j, choice in enumerate(['A', 'B', 'C', 'D']):
            center_x = 100 + j * 100
            center_y = 100 + i * 100
            
            # Draw bubble circle
            color = (0, 0, 0)  # Black border
            if i == 1 and j == 0:  # Fill one bubble for testing
                cv2.circle(image, (center_x, center_y), 15, (0, 0, 0), -1)  # Filled
            else:
                cv2.circle(image, (center_x, center_y), 15, color, 2)  # Outline
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
        cv2.imwrite(f.name, image)
        temp_image_path = f.name
    
    yield temp_image_path
    
    # Cleanup
    if os.path.exists(temp_image_path):
        os.remove(temp_image_path)

@pytest.fixture
def auth_headers(client):
    """Get authentication headers for tests"""
    # First, we need to create a test teacher or use existing one
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@school.edu.vn",
        "password": "admin123"
    })
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    else:
        # Fallback for tests
        return {"Authorization": "Bearer test_token"}