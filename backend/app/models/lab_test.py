"""
Lab test recommendation model.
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

from app.models.base import BaseModel
from app.models.symptom_analysis import Department


class LabTestRecommendation(BaseModel):
    """
    Stores AI-generated lab test recommendations based on a symptom analysis.
    """
    __tablename__ = "lab_test_recommendations"

    # Owner
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Optional link to the source symptom analysis
    symptom_analysis_id = Column(
        Integer,
        ForeignKey("symptom_analyses.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Input
    symptoms_text = Column(Text, nullable=False)
    conditions_text = Column(Text, nullable=False)  # possible conditions as text
    department = Column(
        SQLEnum(Department, native_enum=False, length=30),
        nullable=False,
    )
    language = Column(String(20), nullable=False, default="en")

    # AI Output
    recommended_tests = Column(JSON, nullable=True)  # list of {name, purpose, urgency, reference_range}
    notes = Column(Text, nullable=True)
    disclaimer = Column(Text, nullable=True)
    raw_ai_response = Column(JSON, nullable=True)

    # Relationships
    user = relationship("User", back_populates="lab_test_recommendations")
    symptom_analysis = relationship(
        "SymptomAnalysis",
        back_populates="lab_test_recommendations",
    )

    def __repr__(self) -> str:
        return (
            f"<LabTestRecommendation(id={self.id}, user_id={self.user_id}, "
            f"dept={self.department})>"
        )