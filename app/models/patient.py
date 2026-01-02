"""Patient model."""

import uuid
from datetime import datetime, date
from sqlalchemy import String, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Patient(Base):
    """Patient entity representing demographic information."""
    
    __tablename__ = "patients"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    ethnicity: Mapped[str] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    diagnoses: Mapped[list["Diagnosis"]] = relationship(
        "Diagnosis", 
        back_populates="patient",
        cascade="all, delete-orphan"
    )
    treatments: Mapped[list["Treatment"]] = relationship(
        "Treatment", 
        back_populates="patient",
        cascade="all, delete-orphan"
    )
    outcomes: Mapped[list["Outcome"]] = relationship(
        "Outcome", 
        back_populates="patient",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Patient(id={self.id}, name={self.first_name} {self.last_name})>"
