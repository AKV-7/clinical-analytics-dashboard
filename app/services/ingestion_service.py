"""Data ingestion service for handling bulk inserts."""

import csv
import io
from typing import Any
from sqlalchemy.orm import Session

from app.models import Patient, Diagnosis, Treatment, Outcome
from app.schemas.patient import PatientCreate
from app.schemas.diagnosis import DiagnosisCreate
from app.schemas.treatment import TreatmentCreate
from app.schemas.outcome import OutcomeCreate


class IngestionService:
    """Service for handling data ingestion operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def ingest_patients(self, patients: list[PatientCreate]) -> dict[str, Any]:
        """Bulk insert patients."""
        created = []
        errors = []
        
        for i, patient_data in enumerate(patients):
            try:
                patient = Patient(
                    id=patient_data.id,
                    first_name=patient_data.first_name,
                    last_name=patient_data.last_name,
                    date_of_birth=patient_data.date_of_birth,
                    gender=patient_data.gender,
                    ethnicity=patient_data.ethnicity
                )
                self.db.add(patient)
                self.db.flush()
                created.append(patient.id)
            except Exception as e:
                errors.append({"index": i, "error": str(e)})
        
        if created:
            self.db.commit()
        
        return {
            "created_count": len(created),
            "created_ids": created,
            "error_count": len(errors),
            "errors": errors
        }
    
    def ingest_diagnoses(self, diagnoses: list[DiagnosisCreate]) -> dict[str, Any]:
        """Bulk insert diagnoses."""
        created = []
        errors = []
        
        for i, diag_data in enumerate(diagnoses):
            try:
                # Verify patient exists
                patient = self.db.query(Patient).filter(Patient.id == diag_data.patient_id).first()
                if not patient:
                    errors.append({"index": i, "error": f"Patient {diag_data.patient_id} not found"})
                    continue
                
                diagnosis = Diagnosis(
                    id=diag_data.id,
                    patient_id=diag_data.patient_id,
                    icd_code=diag_data.icd_code,
                    description=diag_data.description,
                    diagnosis_date=diag_data.diagnosis_date,
                    severity=diag_data.severity
                )
                self.db.add(diagnosis)
                self.db.flush()
                created.append(diagnosis.id)
            except Exception as e:
                errors.append({"index": i, "error": str(e)})
        
        if created:
            self.db.commit()
        
        return {
            "created_count": len(created),
            "created_ids": created,
            "error_count": len(errors),
            "errors": errors
        }
    
    def ingest_treatments(self, treatments: list[TreatmentCreate]) -> dict[str, Any]:
        """Bulk insert treatments."""
        created = []
        errors = []
        
        for i, treat_data in enumerate(treatments):
            try:
                # Verify patient exists
                patient = self.db.query(Patient).filter(Patient.id == treat_data.patient_id).first()
                if not patient:
                    errors.append({"index": i, "error": f"Patient {treat_data.patient_id} not found"})
                    continue
                
                treatment = Treatment(
                    id=treat_data.id,
                    patient_id=treat_data.patient_id,
                    diagnosis_id=treat_data.diagnosis_id,
                    treatment_type=treat_data.treatment_type,
                    medication=treat_data.medication,
                    dosage=treat_data.dosage,
                    start_date=treat_data.start_date,
                    end_date=treat_data.end_date,
                    notes=treat_data.notes
                )
                self.db.add(treatment)
                self.db.flush()
                created.append(treatment.id)
            except Exception as e:
                errors.append({"index": i, "error": str(e)})
        
        if created:
            self.db.commit()
        
        return {
            "created_count": len(created),
            "created_ids": created,
            "error_count": len(errors),
            "errors": errors
        }
    
    def ingest_outcomes(self, outcomes: list[OutcomeCreate]) -> dict[str, Any]:
        """Bulk insert outcomes."""
        created = []
        errors = []
        
        for i, outcome_data in enumerate(outcomes):
            try:
                # Verify patient exists
                patient = self.db.query(Patient).filter(Patient.id == outcome_data.patient_id).first()
                if not patient:
                    errors.append({"index": i, "error": f"Patient {outcome_data.patient_id} not found"})
                    continue
                
                outcome = Outcome(
                    id=outcome_data.id,
                    patient_id=outcome_data.patient_id,
                    treatment_id=outcome_data.treatment_id,
                    outcome_type=outcome_data.outcome_type,
                    status=outcome_data.status,
                    outcome_date=outcome_data.outcome_date,
                    notes=outcome_data.notes
                )
                self.db.add(outcome)
                self.db.flush()
                created.append(outcome.id)
            except Exception as e:
                errors.append({"index": i, "error": str(e)})
        
        if created:
            self.db.commit()
        
        return {
            "created_count": len(created),
            "created_ids": created,
            "error_count": len(errors),
            "errors": errors
        }
    
    def parse_csv(self, content: str, entity_type: str) -> list[dict]:
        """Parse CSV content into a list of dictionaries."""
        reader = csv.DictReader(io.StringIO(content))
        return list(reader)
