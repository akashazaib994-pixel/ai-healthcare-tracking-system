"""
Symptom analysis model - stores AI symptom analyses.
"""
from sqlalchemy import (
    Column,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class Department(str, enum.Enum):
    """Supported medical departments."""
    GENERAL_MEDICINE = "general_medicine"
    CARDIOLOGY = "cardiology"
    AUTO = "auto"


class Severity(str, enum.Enum):
    """Severity levels."""
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"


class Urgency(str, enum.Enum):
    """Urgency levels."""
    ROUTINE = "routine"
    SOON = "soon"
    IMMEDIATE = "immediate"


class SymptomAnalysis(BaseModel):
    """
    Stores AI-powered symptom analysis results.
    """
    __tablename__ = "symptom_analyses"

    # Owner
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Input
    symptoms_text = Column(Text, nullable=False)
    language = Column(String(20), nullable=False, default="en")
    requested_department = Column(
        SQLEnum(Department, native_enum=False, length=30),
        default=Department.AUTO,
        nullable=False,
    )

    # AI Output
    detected_department = Column(String(50), nullable=True)
    detection_confidence = Column(Float, nullable=True)
    severity_level = Column(
        SQLEnum(Severity, native_enum=False, length=20), nullable=True
    )
    urgency = Column(
        SQLEnum(Urgency, native_enum=False, length=20), nullable=True
    )
    possible_conditions = Column(JSON, nullable=True)
    recommended_actions = Column(JSON, nullable=True)
    red_flags = Column(JSON, nullable=True)
    disclaimer = Column(Text, nullable=True)

    # Raw AI response (for debugging)
    raw_ai_response = Column(JSON, nullable=True)

    # Relationships
    user = relationship("User", back_populates="symptom_analyses")
    lab_test_recommendations = relationship(
        "LabTestRecommendation",
        back_populates="symptom_analysis",
        cascade="all, delete-orphan",
    )
    medicine_recommendations = relationship(
        "MedicineRecommendation",
        back_populates="symptom_analysis",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return (
            f"<SymptomAnalysis(id={self.id}, user_id={self.user_id}, "
            f"dept={self.detected_department}, severity={self.severity_level})>"
        )