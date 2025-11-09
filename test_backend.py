#!/usr/bin/env python3
"""
Simple test script to verify backend functionality.
"""
from fastapi.testclient import TestClient
from app import app

def test_backend():
    """Test basic backend functionality."""
    client = TestClient(app)
    
    print("=" * 50)
    print("Testing Backend API")
    print("=" * 50)
    
    # Test root endpoint
    print("\n1. Testing root endpoint...")
    response = client.get("/")
    assert response.status_code == 200
    print(f"   ✅ Root endpoint: {response.json()}")
    
    # Test health endpoint
    print("\n2. Testing health endpoint...")
    response = client.get("/health")
    assert response.status_code == 200
    print(f"   ✅ Health endpoint: {response.json()}")
    
    # Test API docs
    print("\n3. Testing API documentation...")
    response = client.get("/docs")
    assert response.status_code == 200
    print(f"   ✅ API docs available at /docs")
    
    # Test clothing list endpoint
    print("\n4. Testing clothing list endpoint...")
    response = client.get("/api/v1/clothing/list")
    assert response.status_code == 200
    print(f"   ✅ Clothing list: {response.json()}")
    
    # Test video status endpoint
    print("\n5. Testing video status endpoint...")
    response = client.get("/api/v1/video/status/test-job-id")
    assert response.status_code == 200
    print(f"   ✅ Video status: {response.json()}")
    
    # Test model info endpoint (should return 404 for non-existent model)
    print("\n6. Testing model info endpoint...")
    response = client.get("/api/v1/model/nonexistent/info")
    assert response.status_code == 404
    print(f"   ✅ Model info (404 for non-existent): {response.status_code}")
    
    print("\n" + "=" * 50)
    print("✅ All basic tests passed!")
    print("=" * 50)
    print("\nBackend is working correctly!")
    print("Note: Full 3D reconstruction requires Python 3.11/3.12 with MediaPipe and Open3D")
    print("Current setup works with fallback methods for basic functionality.")

if __name__ == "__main__":
    test_backend()

