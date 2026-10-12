"""
Medicine recommendation routes.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.medicine import (
    MedicineListResponse,
    MedicineRecommendationRequest,
    MedicineRecommendationResponse,
)
from app.services.medicine_service import MedicineService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/analysis/medicines", tags=["Medicines"])


@router.post(
    "",
    response_model=MedicineRecommendationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Get AI-powered medicine recommendations",
    description=(
        "Submit a condition + symptoms and receive AI-recommended medicines "
        "with dosages, side effects, contraindications, and safety warnings. "
        "The system checks the user's allergies before suggesting medicines. "
        "Recommendations are PRELIMINARY only and do NOT replace medical advice."
    ),
)
def recommend_medicines(
    data: MedicineRecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get preliminary medicine recommendations.

    - **condition**: The diagnosed or suspected condition
    - **symptoms**: Original symptoms (5+ characters)
    - **department**: auto, general_medicine, or cardiology
    - **language**: Optional. Uses user preference if not set.
    - **symptom_analysis_id**: Optional link to prior symptom analysis
    """
    record = MedicineService.recommend_medicines(db, current_user, data)
    return MedicineRecommendationResponse.model_validate(record)


@router.get(
    "",
    response_model=MedicineListResponse,
    summary="List user's medicine recommendations",
)
def list_recommendations(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    department: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List the current user's medicine recommendations."""
    total, items = MedicineService.list_user_recommendations(
        db, current_user, limit=limit, offset=offset, department=department
    )
    return MedicineListResponse(
        total=total,
        items=[MedicineRecommendationResponse.model_validate(r) for r in items],
    )


@router.get(
    "/{recommendation_id}",
    response_model=MedicineRecommendationResponse,
    summary="Get a specific medicine recommendation",
)
def get_recommendation(
    recommendation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get one of the current user's medicine recommendations by ID."""
    record = MedicineService.get_recommendation(db, current_user, recommendation_id)
    return MedicineRecommendationResponse.model_validate(record)


@router.delete(
    "/{recommendation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a medicine recommendation",
)
def delete_recommendation(
    recommendation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete one of the current user's recommendations."""
    MedicineService.delete_recommendation(db, current_user, recommendation_id)