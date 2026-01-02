"""Diagnosis Pydantic schemas for request/response validation."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class DiagnosisBase(BaseModel):
    """Base schema for Diagnosis with common fields."""
    patient_id: str = Field(..., description="UUID of the patient")
    icd_code: str = Field(..., min_length=1, max_length=20)
    description: str = Field(..., min_length=1)
    diagnosis_date: date
    severity: Optional[str] = Field(None, pattern="^(mild|moderate|severe)$")


class DiagnosisCreate(DiagnosisBase):
    """Schema for creating a new diagnosis."""
    id: Optional[str] = Field(None, description="Optional UUID, auto-generated if not provided")


class DiagnosisRead(DiagnosisBase):
    """Schema for reading diagnosis data."""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class DiagnosisBulkCreate(BaseModel):
    """Schema for bulk diagnosis creation."""
    diagnoses: list[DiagnosisCreate]
