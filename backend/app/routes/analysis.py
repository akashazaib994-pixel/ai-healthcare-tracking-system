"""
Analysis routes - symptom analysis endpoints.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.analysis import (
    AnalysisStatisticsResponse,
    SymptomAnalysisListResponse,
    SymptomAnalysisRequest,
    SymptomAnalysisResponse,
)
from app.services.analysis_service import AnalysisService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/analysis", tags=["Analysis"])


@router.post(
    "/symptoms",
    response_model=SymptomAnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analyze symptoms with AI",
    description=(
        "Submit symptoms (text) and receive AI-powered preliminary analysis. "
        "If department is set to 'auto', the AI detects the appropriate department "
        "(General Medicine or Cardiology). Response is generated in the user's "
        "preferred language (English, Urdu, or Roman Urdu)."
    ),
)
def analyze_symptoms(
    data: SymptomAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Analyze symptoms and store the result.

    - **symptoms**: Text describing the patient's symptoms (5+ characters)
    - **department**: `auto` (default), `general_medicine`, or `cardiology`
    - **language**: Optional. If not set, uses user's preferred_language
    """
    analysis = AnalysisService.analyze_symptoms(db, current_user, data)
    return SymptomAnalysisResponse.model_validate(analysis)


@router.get(
    "/symptoms",
    response_model=SymptomAnalysisListResponse,
    summary="List user's past symptom analyses",
    description=(
        "Returns the current user's past symptom analyses, newest first. "
        "Optional filters: department (general_medicine/cardiology), "
        "severity (mild/moderate/severe)."
    ),
)
def list_analyses(
    limit: int = Query(20, ge=1, le=100, description="Max results per page"),
    offset: int = Query(0, ge=0, description="Skip N results"),
    department: Optional[str] = Query(
        None,
        description="Filter by department: general_medicine or cardiology",
    ),
    severity: Optional[str] = Query(
        None,
        description="Filter by severity: mild, moderate, or severe",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List the current user's past symptom analyses.

    - **limit**: 1-100 (default: 20)
    - **offset**: Skip N results (for pagination)
    - **department**: Optional filter (general_medicine or cardiology)
    - **severity**: Optional filter (mild, moderate, severe)
    """
    total, items = AnalysisService.list_user_analyses(
        db,
        current_user,
        limit=limit,
        offset=offset,
        department=department,
        severity=severity,
    )
    return SymptomAnalysisListResponse(
        total=total,
        items=[SymptomAnalysisResponse.model_validate(a) for a in items],
    )


@router.get(
    "/symptoms/statistics",
    response_model=AnalysisStatisticsResponse,
    summary="Get analysis statistics",
    description=(
        "Returns counts of the current user's analyses, "
        "grouped by department and severity."
    ),
)
def get_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get statistics about the current user's analyses."""
    stats = AnalysisService.get_user_statistics(db, current_user)
    return AnalysisStatisticsResponse(**stats)


@router.get(
    "/symptoms/{analysis_id}",
    response_model=SymptomAnalysisResponse,
    summary="Get a specific analysis",
)
def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get one of the current user's past analyses by ID."""
    analysis = AnalysisService.get_analysis(db, current_user, analysis_id)
    return SymptomAnalysisResponse.model_validate(analysis)


@router.delete(
    "/symptoms/{analysis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an analysis",
)
def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete one of the current user's analyses."""
    AnalysisService.delete_analysis(db, current_user, analysis_id)