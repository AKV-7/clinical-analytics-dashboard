"""Diagnosis model."""

import uuid
from datetime import datetime, date
from sqlalchemy import String, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Diagnosis(Base):
    """Diagnosis entity representing patient diagnoses with ICD codes."""
    
    __tablename__ = "diagnoses"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    icd_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosis_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=True)  # mild, moderate, severe
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        nullable=False
    )
    
    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="diagnoses")
    treatments: Mapped[list["Treatment"]] = relationship(
        "Treatment", 
        back_populates="diagnosis",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Diagnosis(id={self.id}, icd_code={self.icd_code})>"
