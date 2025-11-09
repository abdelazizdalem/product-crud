import os

# Set DATABASE_URL for tests to prevent import errors
if not os.getenv("DATABASE_URL"):
    os.environ["DATABASE_URL"] = "sqlite:///./dummy.db"


import pytest
from app.routers.product_variants_router import productVariantsRouter
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import MagicMock
import fakeredis

from app.database import Base, get_db
from app.redis_client import get_redis
from fastapi import FastAPI
from app.models.product import Product, ProductVariant
from app.routers.products_router import productsRouter


# Test database setup
TEST_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="function")
def test_db():
    """Create a fresh test database for each test"""
    engine = create_engine(
        TEST_DATABASE_URL, 
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def mock_redis():
    """Create a fake Redis client for testing"""
    return fakeredis.FakeRedis(decode_responses=True)


@pytest.fixture(scope="function")
def test_app():
    """Create a test app without the lifespan that connects to PostgreSQL"""
    app = FastAPI()  # Create app without lifespan
    app.include_router(productsRouter)
    app.include_router(productVariantsRouter)  # Add this line

    # Add the root endpoint if needed
    @app.get("/")
    def hello_world():
        return {"hello": "world"}
    
    return app


@pytest.fixture(scope="function")
def client(test_app, test_db, mock_redis):
    """Create a test client with overridden dependencies"""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    def override_get_redis():
        return mock_redis
    
    test_app.dependency_overrides[get_db] = override_get_db
    test_app.dependency_overrides[get_redis] = override_get_redis
    
    with TestClient(test_app) as test_client:
        yield test_client
    
    test_app.dependency_overrides.clear()


@pytest.fixture
def mock_admin_token(monkeypatch):
    """Mock the admin authentication"""
    def mock_require_admin():
        return {"user_id": 1, "role": "admin"}
    
    from app.auth import auth
    monkeypatch.setattr(auth, "require_admin", lambda: mock_require_admin())
    return mock_require_admin


@pytest.fixture
def sample_product_data():
    """Sample product data for testing"""
    return {
        "name": "Test Product",
        "description": "This is a test product description",
        "guaranteed": True
    }


@pytest.fixture
def sample_product_update_data():
    """Sample product update data for testing"""
    return {
        "name": "Updated Test Product",
        "description": "This is an updated description",
        "guaranteed": False
    }


@pytest.fixture
def sample_variant_data():
    """Sample product variant data for testing"""
    return {
        "product_id": 1,  # Will be replaced in tests with actual product ID
        "color": "Red",
        "size": "M",
        "image_url": "https://example.com/image.jpg",
        "price": 2999,  # $29.99
        "in_stock": True
    }


@pytest.fixture
def sample_variant_update_data():
    """Sample variant update data for testing"""
    return {
        "color": "Blue",
        "size": "L",
        "price": 3999,  # $39.99
        "in_stock": False
    }


@pytest.fixture
def created_product(client, sample_product_data, mock_admin_token):
    """Create a product for testing variants"""
    response = client.post("/products/", json=sample_product_data)
    return response.json()