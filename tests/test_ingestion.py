"""Tests for data ingestion endpoints."""

import pytest


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self, client):
        """Test basic health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_database_health_check(self, client):
        """Test database health check endpoint."""
        response = client.get("/health/db")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"


class TestPatientIngestion:
    """Test patient ingestion endpoints."""
    
    def test_ingest_patients_bulk(self, client, sample_patients):
        """Test bulk patient ingestion."""
        response = client.post(
            "/api/v1/ingest/patients",
            json={"patients": sample_patients}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["created_count"] == 3
        assert len(data["created_ids"]) == 3
        assert data["error_count"] == 0
    
    def test_ingest_patients_json_array(self, client, sample_patients):
        """Test patient ingestion with JSON array."""
        response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        assert response.status_code == 200
        data = response.json()
        assert data["created_count"] == 3
    
    def test_ingest_patient_validation_error(self, client):
        """Test patient ingestion with invalid data."""
        invalid_patients = [{"first_name": "John"}]  # Missing required fields
        response = client.post(
            "/api/v1/ingest/patients/json",
            json=invalid_patients
        )
        assert response.status_code == 422  # Validation error


class TestDiagnosisIngestion:
    """Test diagnosis ingestion endpoints."""
    
    def test_ingest_diagnoses(self, client, sample_patients, sample_diagnoses):
        """Test diagnosis ingestion linked to patients."""
        # First create patients
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_ids = patient_response.json()["created_ids"]
        
        # Add patient_id to diagnoses
        diagnoses_with_patient = [
            {**diag, "patient_id": patient_ids[0]}
            for diag in sample_diagnoses
        ]
        
        response = client.post(
            "/api/v1/ingest/diagnoses/json",
            json=diagnoses_with_patient
        )
        assert response.status_code == 200
        data = response.json()
        assert data["created_count"] == 2
    
    def test_ingest_diagnosis_invalid_patient(self, client, sample_diagnoses):
        """Test diagnosis ingestion with non-existent patient."""
        diagnoses_with_fake_patient = [
            {**sample_diagnoses[0], "patient_id": "fake-uuid-12345"}
        ]
        
        response = client.post(
            "/api/v1/ingest/diagnoses/json",
            json=diagnoses_with_fake_patient
        )
        assert response.status_code == 200
        data = response.json()
        assert data["created_count"] == 0
        assert data["error_count"] == 1


class TestTreatmentIngestion:
    """Test treatment ingestion endpoints."""
    
    def test_ingest_treatments(self, client, sample_patients, sample_treatments):
        """Test treatment ingestion linked to patients."""
        # First create patients
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_ids = patient_response.json()["created_ids"]
        
        # Add patient_id to treatments
        treatments_with_patient = [
            {**treat, "patient_id": patient_ids[0]}
            for treat in sample_treatments
        ]
        
        response = client.post(
            "/api/v1/ingest/treatments/json",
            json=treatments_with_patient
        )
        assert response.status_code == 200
        data = response.json()
        assert data["created_count"] == 2


class TestOutcomeIngestion:
    """Test outcome ingestion endpoints."""
    
    def test_ingest_outcomes(self, client, sample_patients, sample_outcomes):
        """Test outcome ingestion linked to patients."""
        # First create patients
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_ids = patient_response.json()["created_ids"]
        
        # Add patient_id to outcomes
        outcomes_with_patient = [
            {**outcome, "patient_id": patient_ids[0]}
            for outcome in sample_outcomes
        ]
        
        response = client.post(
            "/api/v1/ingest/outcomes/json",
            json=outcomes_with_patient
        )
        assert response.status_code == 200
        data = response.json()
        assert data["created_count"] == 2
