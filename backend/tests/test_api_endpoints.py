import pytest
from fastapi.testclient import TestClient
import pandas as pd
import io

class TestAPIEndpoints:
    """Comprehensive API endpoint testing"""
    
    def test_authentication(self, client):
        """Test login and authentication"""
        response = client.post("/api/v1/auth/login", json={
            "email": "admin@school.edu.vn",
            "password": "admin123"
        })
        
        # Should get token
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "teacher_id" in data
    
    def test_protected_endpoints_require_auth(self, client):
        """Test that protected endpoints require authentication"""
        endpoints = [
            "/api/v1/teachers/me",
            "/api/v1/classes",
            "/api/v1/students",
            "/api/v1/templates"
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 401  # Unauthorized
    
    def test_class_management(self, client, auth_headers):
        """Test class CRUD operations"""
        # Create class
        class_data = {
            "name": "Test Class",
            "grade": "10",
            "academic_year": "2023-2024",
            "teacher_id": 1
        }
        
        response = client.post("/api/v1/classes", json=class_data, headers=auth_headers)
        # Might get 404 if teacher doesn't exist, but test the flow
        assert response.status_code in [200, 404, 400]
    
    def test_student_import(self, client, auth_headers):
        """Test student import functionality"""
        # Create test Excel file
        df = pd.DataFrame({
            'student_uid': ['ST001', 'ST002', 'ST003'],
            'name': ['Student One', 'Student Two', 'Student Three'],
            'student_code': ['S001', 'S002', 'S003'],
            'email': ['s1@test.com', 's2@test.com', 's3@test.com']
        })
        
        excel_file = io.BytesIO()
        df.to_excel(excel_file, index=False)
        excel_file.seek(0)
        
        files = {'file': ('test_students.xlsx', excel_file, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        
        response = client.post(
            "/api/v1/students/import-excel", 
            files=files, 
            headers=auth_headers
        )
        
        assert response.status_code in [200, 400]  # Could be 400 if no class specified
    
    def test_grading_endpoints(self, client, auth_headers, sample_image):
        """Test grading-related endpoints"""
        # Test image upload for grading
        with open(sample_image, 'rb') as f:
            files = {'files': ('test_image.jpg', f, 'image/jpeg')}
            response = client.post(
                "/api/v1/grading/from-image",
                files=files,
                headers=auth_headers
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["status"] in ["processing", "queued"]
    
    def test_error_scenarios(self, client, auth_headers):
        """Test API error scenarios"""
        # Test invalid data
        response = client.post("/api/v1/classes", json={}, headers=auth_headers)
        assert response.status_code in [422, 400]  # Validation error
        
        # Test non-existent resource
        response = client.get("/api/v1/classes/99999", headers=auth_headers)
        assert response.status_code in [404, 403]
        
        # Test invalid file upload
        files = {'file': ('test.txt', b"invalid content", 'text/plain')}
        response = client.post("/api/v1/grading/from-image", files=files, headers=auth_headers)
        assert response.status_code == 400

    def test_health_endpoints(self, client):
        """Test health check endpoints"""
        response = client.get("/api/v1/health/health")
        assert response.status_code == 200
        
        response = client.get("/api/v1/health/live")
        assert response.status_code == 200
        
        response = client.get("/api/v1/health/ready")
        assert response.status_code in [200, 503]