"""Treatment Pydantic schemas for request/response validation."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class TreatmentBase(BaseModel):
    """Base schema for Treatment with common fields."""
    patient_id: str = Field(..., description="UUID of the patient")
    diagnosis_id: Optional[str] = Field(None, description="UUID of the related diagnosis")
    treatment_type: str = Field(..., min_length=1, max_length=50)
    medication: Optional[str] = Field(None, max_length=100)
    dosage: Optional[str] = Field(None, max_length=50)
    start_date: date
    end_date: Optional[date] = None
    notes: Optional[str] = None


class TreatmentCreate(TreatmentBase):
    """Schema for creating a new treatment."""
    id: Optional[str] = Field(None, description="Optional UUID, auto-generated if not provided")


class TreatmentRead(TreatmentBase):
    """Schema for reading treatment data."""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class TreatmentBulkCreate(BaseModel):
    """Schema for bulk treatment creation."""
    treatments: list[TreatmentCreate]
