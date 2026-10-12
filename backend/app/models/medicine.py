"""
Medicine recommendation model.
"""
from sqlalchemy import (
    Column,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.models.base import BaseModel
from app.models.symptom_analysis import Department


class MedicineRecommendation(BaseModel):
    """
    Stores AI-generated medicine recommendations based on symptom analysis
    and/or lab test results.
    """
    __tablename__ = "medicine_recommendations"

    # Owner
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Optional link to source analysis
    symptom_analysis_id = Column(
        Integer,
        ForeignKey("symptom_analyses.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Input
    condition = Column(Text, nullable=False)
    symptoms_text = Column(Text, nullable=False)
    department = Column(
        SQLEnum(Department, native_enum=False, length=30),
        nullable=False,
    )
    language = Column(String(20), nullable=False, default="en")

    # Patient context at time of recommendation
    allergies_snapshot = Column(Text, nullable=True)
    weight_kg_snapshot = Column(String(20), nullable=True)
    age_snapshot = Column(Integer, nullable=True)

    # AI Output
    medicines = Column(JSON, nullable=True)  # list of {name, category, dosage, ...}
    safety_notes = Column(Text, nullable=True)
    disclaimer = Column(Text, nullable=True)
    raw_ai_response = Column(JSON, nullable=True)

    # Relationships
    user = relationship("User", back_populates="medicine_recommendations")
    symptom_analysis = relationship(
        "SymptomAnalysis",
        back_populates="medicine_recommendations",
    )

    def __repr__(self) -> str:
        return (
            f"<MedicineRecommendation(id={self.id}, user_id={self.user_id}, "
            f"dept={self.department})>"
        )
    