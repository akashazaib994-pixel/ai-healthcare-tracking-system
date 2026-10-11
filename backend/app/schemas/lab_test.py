"""
Lab test recommendation schemas.
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.symptom_analysis import Department
from app.models.user import Language


# ============================================================
# Request
# ============================================================

class LabTestRequest(BaseModel):
    """Request for lab test recommendations."""
    symptoms: str = Field(..., min_length=5, max_length=5000)
    conditions: str = Field(..., min_length=2, max_length=2000)
    department: Department = Department.AUTO
    language: Optional[Language] = None
    symptom_analysis_id: Optional[int] = None

    @field_validator("symptoms", "conditions")
    @classmethod
    def clean_text(cls, v: str) -> str:
        return v.strip()


# ============================================================
# Response
# ============================================================

class LabTestRecommendationResponse(BaseModel):
    """Response with lab test recommendations."""
    id: int
    symptoms_text: str
    conditions_text: str
    department: Department
    language: str
    symptom_analysis_id: Optional[int] = None
    recommended_tests: Optional[list[Any]] = None
    notes: Optional[str] = None
    disclaimer: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LabTestListResponse(BaseModel):
    """List of lab test recommendations."""
    total: int
    items: list[LabTestRecommendationResponse]