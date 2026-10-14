"""
Analysis schemas - request/response for symptom analysis.
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.symptom_analysis import Department, Severity, Urgency
from app.models.user import Language


# ============================================================
# Request
# ============================================================

class SymptomAnalysisRequest(BaseModel):
    """Request body for symptom analysis."""
    symptoms: str = Field(..., min_length=5, max_length=5000)
    department: Department = Department.AUTO
    language: Optional[Language] = None  # If not provided, uses user's preference

    @field_validator("symptoms")
    @classmethod
    def validate_symptoms(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 5:
            raise ValueError("Symptoms must be at least 5 characters")
        return cleaned


# ============================================================
# Response
# ============================================================

class ConditionItem(BaseModel):
    """A possible condition."""
    name: str
    confidence: Optional[float] = None
    description: Optional[str] = None
    severity: Optional[str] = None


class SymptomAnalysisResponse(BaseModel):
    """Response body for symptom analysis."""
    id: int
    symptoms_text: str
    language: str
    requested_department: Department
    detected_department: Optional[str] = None
    detection_confidence: Optional[float] = None
    severity_level: Optional[Severity] = None
    urgency: Optional[Urgency] = None
    possible_conditions: Optional[list[Any]] = None
    recommended_actions: Optional[list[Any]] = None
    red_flags: Optional[list[Any]] = None
    disclaimer: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SymptomAnalysisListResponse(BaseModel):
    """Response for list of analyses."""
    total: int
    items: list[SymptomAnalysisResponse]

class AnalysisStatisticsResponse(BaseModel):
    """Response for user analysis statistics."""
    total_analyses: int
    by_department: dict
    by_severity: dict

class VoiceSymptomAnalysisRequest(BaseModel):
    """
    Request for voice-based symptom analysis.
    The audio file is uploaded via multipart form data (not this schema).
    This schema is for additional form fields (department, language).
    """
    department: Department = Department.AUTO
    language: Optional[Language] = None


class VoiceSymptomAnalysisResponse(BaseModel):
    """Response with transcription + analysis."""
    transcription: str
    detected_language: Optional[str] = None
    analysis: SymptomAnalysisResponse