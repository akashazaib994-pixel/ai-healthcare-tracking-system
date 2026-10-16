"""
Medical report routes - upload, analyze, list, get, delete.
"""
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Query,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.medical_report import ReportType
from app.models.user import User
from app.schemas.report import (
    MedicalReportAnalysisResponse,
    MedicalReportListResponse,
    MedicalReportResponse,
    ReportAnalysisRequest,
)
from app.services.report_service import ReportService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])


@router.post(
    "/upload",
    response_model=MedicalReportResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a medical report",
)
async def upload_report(
    file: UploadFile = File(..., description="PDF or image file"),
    report_type: Optional[str] = Form(None, description="lab/ecg/xray/ct_scan/ultrasound/other"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a medical report. Call /analyze after upload."""
    rtype = None
    if report_type:
        try:
            rtype = ReportType(report_type.lower())
        except ValueError:
            rtype = ReportType.OTHER

    record = await ReportService.upload_report(db, current_user, file, report_type=rtype)
    return MedicalReportResponse.model_validate(record)


@router.post(
    "/{report_id}/analyze",
    response_model=MedicalReportAnalysisResponse,
    summary="Analyze an uploaded report",
)
def analyze_report(
    report_id: int,
    data: Optional[ReportAnalysisRequest] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run OCR + AI analysis on an uploaded report."""
    request = data or ReportAnalysisRequest()
    record = ReportService.analyze_report(db, current_user, report_id, request)
    return MedicalReportAnalysisResponse.model_validate(record)


@router.get(
    "",
    response_model=MedicalReportListResponse,
    summary="List user's medical reports",
)
def list_reports(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List the current user's medical reports."""
    total, items = ReportService.list_user_reports(
        db, current_user, limit=limit, offset=offset, status_filter=status_filter
    )
    return MedicalReportListResponse(
        total=total,
        items=[MedicalReportResponse.model_validate(r) for r in items],
    )


@router.get(
    "/{report_id}",
    response_model=MedicalReportAnalysisResponse,
    summary="Get a specific report with analysis",
)
def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get one of the current user's reports by ID."""
    record = ReportService.get_report(db, current_user, report_id)
    return MedicalReportAnalysisResponse.model_validate(record)


@router.delete(
    "/{report_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a report",
)
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete one of the current user's reports."""
    ReportService.delete_report(db, current_user, report_id)