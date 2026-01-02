"""Analytics response schemas."""

from datetime import date
from typing import Optional
from pydantic import BaseModel


class CountResult(BaseModel):
    """Generic count result."""
    category: str
    count: int


class PatientCountByGender(BaseModel):
    """Patient count grouped by gender."""
    gender: str
    count: int


class PatientCountByEthnicity(BaseModel):
    """Patient count grouped by ethnicity."""
    ethnicity: str
    count: int


class PatientCountByAgeGroup(BaseModel):
    """Patient count grouped by age range."""
    age_group: str
    count: int


class DiagnosisDistribution(BaseModel):
    """Diagnosis distribution by ICD code."""
    icd_code: str
    description: str
    count: int
    percentage: float


class TreatmentSummary(BaseModel):
    """Treatment summary by type."""
    treatment_type: str
    count: int
    percentage: float


class OutcomeSummary(BaseModel):
    """Outcome summary by status."""
    status: str
    count: int
    percentage: float


class TimeSeriesDataPoint(BaseModel):
    """Single data point for time series analytics."""
    date: date
    count: int


class CohortStats(BaseModel):
    """Cohort-level statistics."""
    total_patients: int
    total_diagnoses: int
    total_treatments: int
    total_outcomes: int
    avg_diagnoses_per_patient: float
    avg_treatments_per_patient: float
    outcome_success_rate: float  # percentage of 'improved' or 'resolved'


class AnalyticsSummary(BaseModel):
    """Overall analytics summary response."""
    patient_counts: list[PatientCountByGender]
    diagnosis_distribution: list[DiagnosisDistribution]
    treatment_summary: list[TreatmentSummary]
    outcome_summary: list[OutcomeSummary]
    cohort_stats: CohortStats
