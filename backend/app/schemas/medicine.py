"""
Medicine recommendation schemas.
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.symptom_analysis import Department
from app.models.user import Language


# ============================================================
# Request
# ============================================================

class MedicineRecommendationRequest(BaseModel):
    """Request for medicine recommendations."""
    condition: str = Field(..., min_length=2, max_length=1000)
    symptoms: str = Field(..., min_length=5, max_length=5000)
    department: Department = Department.AUTO
    language: Optional[Language] = None
    symptom_analysis_id: Optional[int] = None

    @field_validator("condition", "symptoms")
    @classmethod
    def clean_text(cls, v: str) -> str:
        return v.strip()


# ============================================================
# Response
# ============================================================

class MedicineRecommendationResponse(BaseModel):
    """Response with medicine recommendations."""
    id: int
    condition: str
    symptoms_text: str
    department: Department
    language: str
    symptom_analysis_id: Optional[int] = None
    allergies_snapshot: Optional[str] = None
    weight_kg_snapshot: Optional[str] = None
    age_snapshot: Optional[int] = None
    medicines: Optional[list[Any]] = None
    safety_notes: Optional[str] = None
    disclaimer: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MedicineListResponse(BaseModel):
    """List of medicine recommendations."""
    total: int
    items: list[MedicineRecommendationResponse]