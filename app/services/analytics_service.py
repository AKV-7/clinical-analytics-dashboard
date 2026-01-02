"""Analytics service for generating aggregated statistics."""

from datetime import date, timedelta
from typing import Optional
from sqlalchemy import func, and_
from sqlalchemy.orm import Session

from app.models import Patient, Diagnosis, Treatment, Outcome
from app.schemas.analytics import (
    PatientCountByGender,
    PatientCountByEthnicity,
    PatientCountByAgeGroup,
    DiagnosisDistribution,
    TreatmentSummary,
    OutcomeSummary,
    TimeSeriesDataPoint,
    CohortStats
)


class AnalyticsService:
    """Service for generating analytics and aggregated statistics."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_patient_counts_by_gender(self) -> list[PatientCountByGender]:
        """Get patient counts grouped by gender."""
        results = (
            self.db.query(Patient.gender, func.count(Patient.id).label("count"))
            .group_by(Patient.gender)
            .order_by(func.count(Patient.id).desc())
            .all()
        )
        return [PatientCountByGender(gender=r[0], count=r[1]) for r in results]
    
    def get_patient_counts_by_ethnicity(self) -> list[PatientCountByEthnicity]:
        """Get patient counts grouped by ethnicity."""
        results = (
            self.db.query(
                func.coalesce(Patient.ethnicity, "Unknown").label("ethnicity"),
                func.count(Patient.id).label("count")
            )
            .group_by(Patient.ethnicity)
            .order_by(func.count(Patient.id).desc())
            .all()
        )
        return [PatientCountByEthnicity(ethnicity=r[0], count=r[1]) for r in results]
    
    def get_patient_counts_by_age_group(self) -> list[PatientCountByAgeGroup]:
        """Get patient counts grouped by age range."""
        today = date.today()
        
        age_groups = [
            ("0-17", 0, 17),
            ("18-34", 18, 34),
            ("35-49", 35, 49),
            ("50-64", 50, 64),
            ("65+", 65, 200)
        ]
        
        results = []
        for group_name, min_age, max_age in age_groups:
            min_birth = today - timedelta(days=max_age * 365)
            max_birth = today - timedelta(days=min_age * 365)
            
            count = (
                self.db.query(func.count(Patient.id))
                .filter(
                    and_(
                        Patient.date_of_birth <= max_birth,
                        Patient.date_of_birth > min_birth
                    )
                )
                .scalar()
            )
            results.append(PatientCountByAgeGroup(age_group=group_name, count=count or 0))
        
        return results
    
    def get_diagnosis_distribution(self, limit: int = 20) -> list[DiagnosisDistribution]:
        """Get diagnosis distribution by ICD code."""
        total = self.db.query(func.count(Diagnosis.id)).scalar() or 0
        
        if total == 0:
            return []
        
        results = (
            self.db.query(
                Diagnosis.icd_code,
                Diagnosis.description,
                func.count(Diagnosis.id).label("count")
            )
            .group_by(Diagnosis.icd_code, Diagnosis.description)
            .order_by(func.count(Diagnosis.id).desc())
            .limit(limit)
            .all()
        )
        
        return [
            DiagnosisDistribution(
                icd_code=r[0],
                description=r[1][:100] if r[1] else "",
                count=r[2],
                percentage=round((r[2] / total) * 100, 2)
            )
            for r in results
        ]
    
    def get_treatment_summary(self) -> list[TreatmentSummary]:
        """Get treatment distribution by type."""
        total = self.db.query(func.count(Treatment.id)).scalar() or 0
        
        if total == 0:
            return []
        
        results = (
            self.db.query(
                Treatment.treatment_type,
                func.count(Treatment.id).label("count")
            )
            .group_by(Treatment.treatment_type)
            .order_by(func.count(Treatment.id).desc())
            .all()
        )
        
        return [
            TreatmentSummary(
                treatment_type=r[0],
                count=r[1],
                percentage=round((r[1] / total) * 100, 2)
            )
            for r in results
        ]
    
    def get_outcome_summary(self) -> list[OutcomeSummary]:
        """Get outcome distribution by status."""
        total = self.db.query(func.count(Outcome.id)).scalar() or 0
        
        if total == 0:
            return []
        
        results = (
            self.db.query(
                Outcome.status,
                func.count(Outcome.id).label("count")
            )
            .group_by(Outcome.status)
            .order_by(func.count(Outcome.id).desc())
            .all()
        )
        
        return [
            OutcomeSummary(
                status=r[0],
                count=r[1],
                percentage=round((r[1] / total) * 100, 2)
            )
            for r in results
        ]
    
    def get_diagnosis_time_series(
        self, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> list[TimeSeriesDataPoint]:
        """Get diagnosis counts over time."""
        query = self.db.query(
            Diagnosis.diagnosis_date,
            func.count(Diagnosis.id).label("count")
        )
        
        if start_date:
            query = query.filter(Diagnosis.diagnosis_date >= start_date)
        if end_date:
            query = query.filter(Diagnosis.diagnosis_date <= end_date)
        
        results = (
            query
            .group_by(Diagnosis.diagnosis_date)
            .order_by(Diagnosis.diagnosis_date)
            .all()
        )
        
        return [TimeSeriesDataPoint(date=r[0], count=r[1]) for r in results]
    
    def get_treatment_time_series(
        self, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> list[TimeSeriesDataPoint]:
        """Get treatment counts over time (by start_date)."""
        query = self.db.query(
            Treatment.start_date,
            func.count(Treatment.id).label("count")
        )
        
        if start_date:
            query = query.filter(Treatment.start_date >= start_date)
        if end_date:
            query = query.filter(Treatment.start_date <= end_date)
        
        results = (
            query
            .group_by(Treatment.start_date)
            .order_by(Treatment.start_date)
            .all()
        )
        
        return [TimeSeriesDataPoint(date=r[0], count=r[1]) for r in results]
    
    def get_cohort_stats(self) -> CohortStats:
        """Get overall cohort-level statistics."""
        total_patients = self.db.query(func.count(Patient.id)).scalar() or 0
        total_diagnoses = self.db.query(func.count(Diagnosis.id)).scalar() or 0
        total_treatments = self.db.query(func.count(Treatment.id)).scalar() or 0
        total_outcomes = self.db.query(func.count(Outcome.id)).scalar() or 0
        
        # Calculate averages
        avg_diagnoses = total_diagnoses / total_patients if total_patients > 0 else 0
        avg_treatments = total_treatments / total_patients if total_patients > 0 else 0
        
        # Calculate success rate (improved or resolved outcomes)
        successful_outcomes = (
            self.db.query(func.count(Outcome.id))
            .filter(Outcome.status.in_(["improved", "resolved"]))
            .scalar() or 0
        )
        success_rate = (successful_outcomes / total_outcomes * 100) if total_outcomes > 0 else 0
        
        return CohortStats(
            total_patients=total_patients,
            total_diagnoses=total_diagnoses,
            total_treatments=total_treatments,
            total_outcomes=total_outcomes,
            avg_diagnoses_per_patient=round(avg_diagnoses, 2),
            avg_treatments_per_patient=round(avg_treatments, 2),
            outcome_success_rate=round(success_rate, 2)
        )
    
    def get_diagnosis_by_severity(self) -> list[dict]:
        """Get diagnosis counts by severity level."""
        results = (
            self.db.query(
                func.coalesce(Diagnosis.severity, "unknown").label("severity"),
                func.count(Diagnosis.id).label("count")
            )
            .group_by(Diagnosis.severity)
            .order_by(func.count(Diagnosis.id).desc())
            .all()
        )
        return [{"severity": r[0], "count": r[1]} for r in results]
