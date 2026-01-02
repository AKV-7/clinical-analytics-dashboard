"""Outcome Pydantic schemas for request/response validation."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class OutcomeBase(BaseModel):
    """Base schema for Outcome with common fields."""
    patient_id: str = Field(..., description="UUID of the patient")
    treatment_id: Optional[str] = Field(None, description="UUID of the related treatment")
    outcome_type: str = Field(..., min_length=1, max_length=50)
    status: str = Field(..., pattern="^(improved|stable|worsened|resolved)$")
    outcome_date: date
    notes: Optional[str] = None


class OutcomeCreate(OutcomeBase):
    """Schema for creating a new outcome."""
    id: Optional[str] = Field(None, description="Optional UUID, auto-generated if not provided")


class OutcomeRead(OutcomeBase):
    """Schema for reading outcome data."""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class OutcomeBulkCreate(BaseModel):
    """Schema for bulk outcome creation."""
    outcomes: list[OutcomeCreate]
