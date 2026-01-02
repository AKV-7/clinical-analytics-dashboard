"""Outcome model."""

import uuid
from datetime import datetime, date
from sqlalchemy import String, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Outcome(Base):
    """Outcome entity representing treatment outcomes and results."""
    
    __tablename__ = "outcomes"
    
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
    treatment_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("treatments.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    outcome_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, index=True)  # improved, stable, worsened, resolved
    outcome_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        nullable=False
    )
    
    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="outcomes")
    treatment: Mapped["Treatment"] = relationship("Treatment", back_populates="outcomes")
    
    def __repr__(self) -> str:
        return f"<Outcome(id={self.id}, status={self.status})>"
