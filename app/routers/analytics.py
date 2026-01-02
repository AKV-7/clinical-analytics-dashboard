"""Analytics and reporting API endpoints."""

from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import (
    PatientCountByGender,
    PatientCountByEthnicity,
    PatientCountByAgeGroup,
    DiagnosisDistribution,
    TreatmentSummary,
    OutcomeSummary,
    TimeSeriesDataPoint,
    CohortStats,
    AnalyticsSummary
)

router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])


@router.get("/patient-counts/gender", response_model=list[PatientCountByGender])
async def get_patient_counts_by_gender(
    db: Session = Depends(get_db)
) -> list[PatientCountByGender]:
    """Get patient counts grouped by gender."""
    service = AnalyticsService(db)
    return service.get_patient_counts_by_gender()


@router.get("/patient-counts/ethnicity", response_model=list[PatientCountByEthnicity])
async def get_patient_counts_by_ethnicity(
    db: Session = Depends(get_db)
) -> list[PatientCountByEthnicity]:
    """Get patient counts grouped by ethnicity."""
    service = AnalyticsService(db)
    return service.get_patient_counts_by_ethnicity()


@router.get("/patient-counts/age-group", response_model=list[PatientCountByAgeGroup])
async def get_patient_counts_by_age_group(
    db: Session = Depends(get_db)
) -> list[PatientCountByAgeGroup]:
    """Get patient counts grouped by age range."""
    service = AnalyticsService(db)
    return service.get_patient_counts_by_age_group()


@router.get("/diagnosis-distribution", response_model=list[DiagnosisDistribution])
async def get_diagnosis_distribution(
    limit: int = Query(20, ge=1, le=100, description="Maximum number of diagnosis codes to return"),
    db: Session = Depends(get_db)
) -> list[DiagnosisDistribution]:
    """
    Get diagnosis distribution by ICD code.
    
    Returns the top N diagnosis codes by frequency.
    """
    service = AnalyticsService(db)
    return service.get_diagnosis_distribution(limit=limit)


@router.get("/diagnosis-severity")
async def get_diagnosis_by_severity(
    db: Session = Depends(get_db)
) -> list[dict]:
    """Get diagnosis counts grouped by severity level."""
    service = AnalyticsService(db)
    return service.get_diagnosis_by_severity()


@router.get("/treatment-summary", response_model=list[TreatmentSummary])
async def get_treatment_summary(
    db: Session = Depends(get_db)
) -> list[TreatmentSummary]:
    """Get treatment distribution by type."""
    service = AnalyticsService(db)
    return service.get_treatment_summary()


@router.get("/outcome-summary", response_model=list[OutcomeSummary])
async def get_outcome_summary(
    db: Session = Depends(get_db)
) -> list[OutcomeSummary]:
    """Get outcome distribution by status."""
    service = AnalyticsService(db)
    return service.get_outcome_summary()


@router.get("/cohort-stats", response_model=CohortStats)
async def get_cohort_stats(
    db: Session = Depends(get_db)
) -> CohortStats:
    """
    Get cohort-level statistics.
    
    Returns overall counts and averages for the entire dataset.
    """
    service = AnalyticsService(db)
    return service.get_cohort_stats()


@router.get("/time-series/diagnoses", response_model=list[TimeSeriesDataPoint])
async def get_diagnosis_time_series(
    start_date: Optional[date] = Query(None, description="Start date for filtering (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date for filtering (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
) -> list[TimeSeriesDataPoint]:
    """
    Get diagnosis counts over time.
    
    Returns daily counts of diagnoses within the specified date range.
    """
    service = AnalyticsService(db)
    return service.get_diagnosis_time_series(start_date=start_date, end_date=end_date)


@router.get("/time-series/treatments", response_model=list[TimeSeriesDataPoint])
async def get_treatment_time_series(
    start_date: Optional[date] = Query(None, description="Start date for filtering (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date for filtering (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
) -> list[TimeSeriesDataPoint]:
    """
    Get treatment counts over time.
    
    Returns daily counts of treatments within the specified date range.
    """
    service = AnalyticsService(db)
    return service.get_treatment_time_series(start_date=start_date, end_date=end_date)


@router.get("/summary", response_model=AnalyticsSummary)
async def get_analytics_summary(
    db: Session = Depends(get_db)
) -> AnalyticsSummary:
    """
    Get comprehensive analytics summary.
    
    Returns all analytics data in a single response for dashboard consumption.
    """
    service = AnalyticsService(db)
    
    return AnalyticsSummary(
        patient_counts=service.get_patient_counts_by_gender(),
        diagnosis_distribution=service.get_diagnosis_distribution(limit=10),
        treatment_summary=service.get_treatment_summary(),
        outcome_summary=service.get_outcome_summary(),
        cohort_stats=service.get_cohort_stats()
    )
