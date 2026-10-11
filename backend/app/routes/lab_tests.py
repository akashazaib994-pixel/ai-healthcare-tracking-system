"""
Lab test recommendation routes.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.lab_test import (
    LabTestListResponse,
    LabTestRecommendationResponse,
    LabTestRequest,
)
from app.services.lab_test_service import LabTestService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/analysis/lab-tests", tags=["Lab Tests"])


@router.post(
    "",
    response_model=LabTestRecommendationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Get AI-powered lab test recommendations",
    description=(
        "Submit symptoms + possible conditions and receive AI-recommended "
        "lab tests. Optionally links to a previous symptom analysis."
    ),
)
def recommend_lab_tests(
    data: LabTestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get lab test recommendations.

    - **symptoms**: Original symptoms (5+ characters)
    - **conditions**: Possible conditions from symptom analysis
    - **department**: auto, general_medicine, or cardiology
    - **language**: Optional. Uses user preference if not set.
    - **symptom_analysis_id**: Optional link to a prior symptom analysis
    """
    record = LabTestService.recommend_tests(db, current_user, data)
    return LabTestRecommendationResponse.model_validate(record)


@router.get(
    "",
    response_model=LabTestListResponse,
    summary="List user's lab test recommendations",
)
def list_recommendations(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    department: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List the current user's lab test recommendations."""
    total, items = LabTestService.list_user_recommendations(
        db, current_user, limit=limit, offset=offset, department=department
    )
    return LabTestListResponse(
        total=total,
        items=[LabTestRecommendationResponse.model_validate(r) for r in items],
    )


@router.get(
    "/{recommendation_id}",
    response_model=LabTestRecommendationResponse,
    summary="Get a specific lab test recommendation",
)
def get_recommendation(
    recommendation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get one of the current user's recommendations by ID."""
    record = LabTestService.get_recommendation(db, current_user, recommendation_id)
    return LabTestRecommendationResponse.model_validate(record)


@router.delete(
    "/{recommendation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a lab test recommendation",
)
def delete_recommendation(
    recommendation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete one of the current user's recommendations."""
    LabTestService.delete_recommendation(db, current_user, recommendation_id)