"""Tests for analytics endpoints."""

import pytest


class TestPatientAnalytics:
    """Test patient analytics endpoints."""
    
    def test_patient_counts_by_gender_empty(self, client):
        """Test patient counts by gender with no data."""
        response = client.get("/api/v1/analytics/patient-counts/gender")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_patient_counts_by_gender(self, client, sample_patients):
        """Test patient counts by gender with data."""
        # First ingest patients
        client.post("/api/v1/ingest/patients/json", json=sample_patients)
        
        response = client.get("/api/v1/analytics/patient-counts/gender")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2  # Male and Female
        
        # Check counts
        gender_counts = {item["gender"]: item["count"] for item in data}
        assert gender_counts.get("Male", 0) == 2
        assert gender_counts.get("Female", 0) == 1
    
    def test_patient_counts_by_ethnicity(self, client, sample_patients):
        """Test patient counts by ethnicity."""
        client.post("/api/v1/ingest/patients/json", json=sample_patients)
        
        response = client.get("/api/v1/analytics/patient-counts/ethnicity")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3  # Three different ethnicities
    
    def test_patient_counts_by_age_group(self, client, sample_patients):
        """Test patient counts by age group."""
        client.post("/api/v1/ingest/patients/json", json=sample_patients)
        
        response = client.get("/api/v1/analytics/patient-counts/age-group")
        assert response.status_code == 200
        data = response.json()
        # Should have all age groups defined
        assert len(data) == 5


class TestDiagnosisAnalytics:
    """Test diagnosis analytics endpoints."""
    
    def test_diagnosis_distribution_empty(self, client):
        """Test diagnosis distribution with no data."""
        response = client.get("/api/v1/analytics/diagnosis-distribution")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_diagnosis_distribution(self, client, sample_patients, sample_diagnoses):
        """Test diagnosis distribution with data."""
        # Create patients first
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_id = patient_response.json()["created_ids"][0]
        
        # Create diagnoses
        diagnoses = [{**d, "patient_id": patient_id} for d in sample_diagnoses]
        client.post("/api/v1/ingest/diagnoses/json", json=diagnoses)
        
        response = client.get("/api/v1/analytics/diagnosis-distribution")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        
        # Check structure
        for item in data:
            assert "icd_code" in item
            assert "count" in item
            assert "percentage" in item
    
    def test_diagnosis_by_severity(self, client, sample_patients, sample_diagnoses):
        """Test diagnosis counts by severity."""
        # Create patients first
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_id = patient_response.json()["created_ids"][0]
        
        # Create diagnoses
        diagnoses = [{**d, "patient_id": patient_id} for d in sample_diagnoses]
        client.post("/api/v1/ingest/diagnoses/json", json=diagnoses)
        
        response = client.get("/api/v1/analytics/diagnosis-severity")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2  # mild and moderate


class TestCohortStats:
    """Test cohort statistics endpoint."""
    
    def test_cohort_stats_empty(self, client):
        """Test cohort stats with no data."""
        response = client.get("/api/v1/analytics/cohort-stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_patients"] == 0
        assert data["total_diagnoses"] == 0
        assert data["total_treatments"] == 0
        assert data["total_outcomes"] == 0
    
    def test_cohort_stats_with_data(self, client, sample_patients, sample_diagnoses, sample_treatments, sample_outcomes):
        """Test cohort stats with data."""
        # Create patients
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_id = patient_response.json()["created_ids"][0]
        
        # Create diagnoses
        diagnoses = [{**d, "patient_id": patient_id} for d in sample_diagnoses]
        client.post("/api/v1/ingest/diagnoses/json", json=diagnoses)
        
        # Create treatments
        treatments = [{**t, "patient_id": patient_id} for t in sample_treatments]
        client.post("/api/v1/ingest/treatments/json", json=treatments)
        
        # Create outcomes
        outcomes = [{**o, "patient_id": patient_id} for o in sample_outcomes]
        client.post("/api/v1/ingest/outcomes/json", json=outcomes)
        
        response = client.get("/api/v1/analytics/cohort-stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_patients"] == 3
        assert data["total_diagnoses"] == 2
        assert data["total_treatments"] == 2
        assert data["total_outcomes"] == 2


class TestAnalyticsSummary:
    """Test analytics summary endpoint."""
    
    def test_analytics_summary(self, client, sample_patients):
        """Test complete analytics summary."""
        client.post("/api/v1/ingest/patients/json", json=sample_patients)
        
        response = client.get("/api/v1/analytics/summary")
        assert response.status_code == 200
        data = response.json()
        
        # Check all expected fields are present
        assert "patient_counts" in data
        assert "diagnosis_distribution" in data
        assert "treatment_summary" in data
        assert "outcome_summary" in data
        assert "cohort_stats" in data


class TestTimeSeriesAnalytics:
    """Test time series analytics endpoints."""
    
    def test_diagnosis_time_series(self, client, sample_patients, sample_diagnoses):
        """Test diagnosis time series analytics."""
        # Create data
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_id = patient_response.json()["created_ids"][0]
        
        diagnoses = [{**d, "patient_id": patient_id} for d in sample_diagnoses]
        client.post("/api/v1/ingest/diagnoses/json", json=diagnoses)
        
        response = client.get("/api/v1/analytics/time-series/diagnoses")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        
        # Check structure
        for item in data:
            assert "date" in item
            assert "count" in item
    
    def test_diagnosis_time_series_with_date_filter(self, client, sample_patients, sample_diagnoses):
        """Test diagnosis time series with date filtering."""
        # Create data
        patient_response = client.post(
            "/api/v1/ingest/patients/json",
            json=sample_patients
        )
        patient_id = patient_response.json()["created_ids"][0]
        
        diagnoses = [{**d, "patient_id": patient_id} for d in sample_diagnoses]
        client.post("/api/v1/ingest/diagnoses/json", json=diagnoses)
        
        response = client.get(
            "/api/v1/analytics/time-series/diagnoses",
            params={"start_date": "2023-01-01", "end_date": "2023-12-31"}
        )
        assert response.status_code == 200
