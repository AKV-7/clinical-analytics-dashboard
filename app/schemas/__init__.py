"""Pydantic schemas package."""

from app.schemas.patient import (
    PatientCreate, PatientRead, PatientUpdate, PatientBulkCreate
)
from app.schemas.diagnosis import (
    DiagnosisCreate, DiagnosisRead, DiagnosisBulkCreate
)
from app.schemas.treatment import (
    TreatmentCreate, TreatmentRead, TreatmentBulkCreate
)
from app.schemas.outcome import (
    OutcomeCreate, OutcomeRead, OutcomeBulkCreate
)

__all__ = [
    "PatientCreate", "PatientRead", "PatientUpdate", "PatientBulkCreate",
    "DiagnosisCreate", "DiagnosisRead", "DiagnosisBulkCreate",
    "TreatmentCreate", "TreatmentRead", "TreatmentBulkCreate",
    "OutcomeCreate", "OutcomeRead", "OutcomeBulkCreate",
]
