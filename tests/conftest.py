"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)
    
    with TestClient(app) as test_client:
        yield test_client
    
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_patients():
    """Sample patient data for testing."""
    return [
        {
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1985-05-15",
            "gender": "Male",
            "ethnicity": "Caucasian"
        },
        {
            "first_name": "Jane",
            "last_name": "Smith",
            "date_of_birth": "1990-08-22",
            "gender": "Female",
            "ethnicity": "Asian"
        },
        {
            "first_name": "Bob",
            "last_name": "Johnson",
            "date_of_birth": "1978-12-01",
            "gender": "Male",
            "ethnicity": "African American"
        }
    ]


@pytest.fixture
def sample_diagnoses():
    """Sample diagnosis data for testing (requires patient_id to be set)."""
    return [
        {
            "icd_code": "E11.9",
            "description": "Type 2 diabetes mellitus",
            "diagnosis_date": "2023-01-15",
            "severity": "moderate"
        },
        {
            "icd_code": "I10",
            "description": "Essential hypertension",
            "diagnosis_date": "2023-02-20",
            "severity": "mild"
        }
    ]


@pytest.fixture
def sample_treatments():
    """Sample treatment data for testing."""
    return [
        {
            "treatment_type": "Medication",
            "medication": "Metformin 500mg",
            "dosage": "2x daily",
            "start_date": "2023-01-20",
            "end_date": "2023-06-20"
        },
        {
            "treatment_type": "Lifestyle Modification",
            "start_date": "2023-01-20",
            "notes": "Diet and exercise plan"
        }
    ]


@pytest.fixture
def sample_outcomes():
    """Sample outcome data for testing."""
    return [
        {
            "outcome_type": "Follow-up Assessment",
            "status": "improved",
            "outcome_date": "2023-03-15",
            "notes": "Blood sugar levels normalized"
        },
        {
            "outcome_type": "Treatment Completion",
            "status": "resolved",
            "outcome_date": "2023-06-20"
        }
    ]
