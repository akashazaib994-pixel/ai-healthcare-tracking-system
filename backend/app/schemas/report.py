"""
Medical report schemas.
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel

from app.models.medical_report import ReportStatus, ReportType
from app.models.user import Language


# ============================================================
# Response
# ============================================================

class MedicalReportResponse(BaseModel):
    """Basic report info (without analysis)."""
    id: int
    original_filename: str
    file_size_bytes: int
    mime_type: str
    report_type: ReportType
    status: ReportStatus
    language: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MedicalReportAnalysisResponse(BaseModel):
    """Full report with AI analysis."""
    id: int
    original_filename: str
    report_type: ReportType
    status: ReportStatus
    language: str

    extracted_text: Optional[str] = None
    ocr_confidence: Optional[str] = None

    summary: Optional[str] = None
    key_findings: Optional[list[Any]] = None
    abnormal_values: Optional[list[Any]] = None
    recommendations: Optional[list[Any]] = None
    disclaimer: Optional[str] = None

    created_at: datetime

    model_config = {"from_attributes": True}


class MedicalReportListResponse(BaseModel):
    """List of medical reports."""
    total: int
    items: list[MedicalReportResponse]


# ============================================================
# Request
# ============================================================

class ReportAnalysisRequest(BaseModel):
    """Request to trigger analysis on an uploaded report."""
    report_type: Optional[ReportType] = None
    language: Optional[Language] = None