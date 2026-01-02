"""Patient Pydantic schemas for request/response validation."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class PatientBase(BaseModel):
    """Base schema for Patient with common fields."""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date
    gender: str = Field(..., min_length=1, max_length=20)
    ethnicity: Optional[str] = Field(None, max_length=50)


class PatientCreate(PatientBase):
    """Schema for creating a new patient."""
    id: Optional[str] = Field(None, description="Optional UUID, auto-generated if not provided")


class PatientUpdate(BaseModel):
    """Schema for updating a patient (all fields optional)."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(None, min_length=1, max_length=20)
    ethnicity: Optional[str] = Field(None, max_length=50)


class PatientRead(PatientBase):
    """Schema for reading patient data."""
    id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PatientBulkCreate(BaseModel):
    """Schema for bulk patient creation."""
    patients: list[PatientCreate]
