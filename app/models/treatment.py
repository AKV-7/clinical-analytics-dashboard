"""Treatment model."""

import uuid
from datetime import datetime, date
from sqlalchemy import String, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Treatment(Base):
    """Treatment entity representing patient treatments and medications."""
    
    __tablename__ = "treatments"
    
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
    diagnosis_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("diagnoses.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    treatment_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    medication: Mapped[str] = mapped_column(String(100), nullable=True)
    dosage: Mapped[str] = mapped_column(String(50), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    end_date: Mapped[date] = mapped_column(Date, nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        nullable=False
    )
    
    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="treatments")
    diagnosis: Mapped["Diagnosis"] = relationship("Diagnosis", back_populates="treatments")
    outcomes: Mapped[list["Outcome"]] = relationship(
        "Outcome", 
        back_populates="treatment",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Treatment(id={self.id}, type={self.treatment_type})>"
