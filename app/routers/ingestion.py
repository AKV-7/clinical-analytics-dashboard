"""Data ingestion API endpoints."""

import csv
import io
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ingestion_service import IngestionService
from app.schemas.patient import PatientCreate, PatientBulkCreate
from app.schemas.diagnosis import DiagnosisCreate, DiagnosisBulkCreate
from app.schemas.treatment import TreatmentCreate, TreatmentBulkCreate
from app.schemas.outcome import OutcomeCreate, OutcomeBulkCreate

router = APIRouter(prefix="/api/v1/ingest", tags=["Data Ingestion"])


@router.post("/patients", response_model=dict)
async def ingest_patients(
    payload: PatientBulkCreate,
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """
    Bulk insert patients.
    
    Accepts a list of patient records and inserts them into the database.
    Returns the count of successfully created records and any errors.
    """
    service = IngestionService(db)
    result = service.ingest_patients(payload.patients)
    return result


@router.post("/patients/json", response_model=dict)
async def ingest_patients_json(
    patients: list[PatientCreate],
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """
    Bulk insert patients from JSON array.
    
    Alternative endpoint that accepts a direct JSON array of patients.
    """
    service = IngestionService(db)
    result = service.ingest_patients(patients)
    return result


@router.post("/diagnoses", response_model=dict)
async def ingest_diagnoses(
    payload: DiagnosisBulkCreate,
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """
    Bulk insert diagnoses.
    
    Accepts a list of diagnosis records linked to existing patients.
    """
    service = IngestionService(db)
    result = service.ingest_diagnoses(payload.diagnoses)
    return result


@router.post("/diagnoses/json", response_model=dict)
async def ingest_diagnoses_json(
    diagnoses: list[DiagnosisCreate],
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bulk insert diagnoses from JSON array."""
    service = IngestionService(db)
    result = service.ingest_diagnoses(diagnoses)
    return result


@router.post("/treatments", response_model=dict)
async def ingest_treatments(
    payload: TreatmentBulkCreate,
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """
    Bulk insert treatments.
    
    Accepts a list of treatment records linked to existing patients.
    """
    service = IngestionService(db)
    result = service.ingest_treatments(payload.treatments)
    return result


@router.post("/treatments/json", response_model=dict)
async def ingest_treatments_json(
    treatments: list[TreatmentCreate],
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bulk insert treatments from JSON array."""
    service = IngestionService(db)
    result = service.ingest_treatments(treatments)
    return result


@router.post("/outcomes", response_model=dict)
async def ingest_outcomes(
    payload: OutcomeBulkCreate,
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """
    Bulk insert outcomes.
    
    Accepts a list of outcome records linked to existing patients and treatments.
    """
    service = IngestionService(db)
    result = service.ingest_outcomes(payload.outcomes)
    return result


@router.post("/outcomes/json", response_model=dict)
async def ingest_outcomes_json(
    outcomes: list[OutcomeCreate],
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bulk insert outcomes from JSON array."""
    service = IngestionService(db)
    result = service.ingest_outcomes(outcomes)
    return result


@router.post("/upload-csv/{entity_type}", response_model=dict)
async def upload_csv(
    entity_type: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> dict[str, Any]:
    """
    Upload CSV file for bulk data ingestion.
    
    Supported entity types: patients, diagnoses, treatments, outcomes
    
    CSV should have headers matching the entity fields.
    """
    if entity_type not in ["patients", "diagnoses", "treatments", "outcomes"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid entity type: {entity_type}. Must be one of: patients, diagnoses, treatments, outcomes"
        )
    
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")
    
    try:
        content = await file.read()
        decoded_content = content.decode('utf-8')
        
        reader = csv.DictReader(io.StringIO(decoded_content))
        records = list(reader)
        
        if not records:
            return {"message": "No records found in CSV", "created_count": 0}
        
        service = IngestionService(db)
        
        if entity_type == "patients":
            patients = [PatientCreate(**record) for record in records]
            result = service.ingest_patients(patients)
        elif entity_type == "diagnoses":
            diagnoses = [DiagnosisCreate(**record) for record in records]
            result = service.ingest_diagnoses(diagnoses)
        elif entity_type == "treatments":
            treatments = [TreatmentCreate(**record) for record in records]
            result = service.ingest_treatments(treatments)
        else:  # outcomes
            outcomes = [OutcomeCreate(**record) for record in records]
            result = service.ingest_outcomes(outcomes)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing CSV: {str(e)}")
