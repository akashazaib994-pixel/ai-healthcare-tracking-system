"""
Lab test recommendation service.
"""
import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.lab_test import LabTestRecommendation
from app.models.symptom_analysis import Department, SymptomAnalysis
from app.models.user import User
from app.schemas.lab_test import LabTestRequest
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


class LabTestService:
    """Service for lab test recommendation logic."""

    @staticmethod
    def _extract_user_context(user: User) -> dict:
        """Extract patient context from user's profile."""
        profile = user.profile
        if not profile:
            return {"age": None, "gender": None}
        return {
            "age": profile.age,
            "gender": profile.gender.value if profile.gender else None,
        }

    @staticmethod
    def recommend_tests(
        db: Session,
        user: User,
        request: LabTestRequest,
    ) -> LabTestRecommendation:
        """
        Full flow:
        1. Determine language
        2. Validate the linked analysis belongs to the user (SECURITY)
        3. Detect department (from linked analysis or request)
        4. Extract user context
        5. Call AI
        6. Save and return
        """
        # 1. Language
        language_code = (
            request.language.value
            if request.language
            else user.preferred_language.value
        )

        # 🛡️ SECURITY FIX: Validate that the symptom_analysis_id belongs to this user
        if request.symptom_analysis_id:
            linked = (
                db.query(SymptomAnalysis)
                .filter(
                    SymptomAnalysis.id == request.symptom_analysis_id,
                    SymptomAnalysis.user_id == user.id,
                )
                .first()
            )
            if not linked:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="The linked symptom analysis was not found or does not belong to you.",
                )

        # 2. Department — if request is AUTO but has linked analysis, use its detected dept
        department_code = request.department.value
        if request.department == Department.AUTO and request.symptom_analysis_id:
            linked = (
                db.query(SymptomAnalysis)
                .filter(
                    SymptomAnalysis.id == request.symptom_analysis_id,
                    SymptomAnalysis.user_id == user.id,
                )
                .first()
            )
            if linked and linked.detected_department:
                department_code = linked.detected_department

        # Ensure department is valid
        valid_depts = [d.value for d in Department]
        if department_code not in valid_depts or department_code == "auto":
            department_code = "general_medicine"

        # 3. User context
        context = LabTestService._extract_user_context(user)

        # 4. Call AI
        logger.info(
            f"Recommending lab tests: user={user.id}, dept={department_code}, "
            f"lang={language_code}"
        )
        try:
            ai_result = AIService.recommend_lab_tests(
                symptoms=request.symptoms,
                conditions=request.conditions,
                department=department_code,
                language=language_code,
                age=context.get("age"),
                gender=context.get("gender"),
            )
        except Exception as e:
            logger.error(f"AI lab test recommendation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI service temporarily unavailable. Please try again.",
            )

        # 5. Save
        record = LabTestRecommendation(
            user_id=user.id,
            symptom_analysis_id=request.symptom_analysis_id,
            symptoms_text=request.symptoms,
            conditions_text=request.conditions,
            department=Department(department_code)
            if department_code in [d.value for d in Department]
            else Department.GENERAL_MEDICINE,
            language=language_code,
            recommended_tests=ai_result.get("recommended_tests"),
            notes=ai_result.get("notes"),
            disclaimer=ai_result.get("disclaimer"),
            raw_ai_response=ai_result,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        logger.info(f"Lab test recommendation saved: id={record.id}")
        return record

    @staticmethod
    def list_user_recommendations(
        db: Session,
        user: User,
        limit: int = 20,
        offset: int = 0,
        department: Optional[str] = None,
    ) -> tuple[int, list[LabTestRecommendation]]:
        """List all lab test recommendations for a user."""
        query = (
            db.query(LabTestRecommendation)
            .filter(LabTestRecommendation.user_id == user.id)
        )
        if department:
            query = query.filter(LabTestRecommendation.department == department)

        query = query.order_by(LabTestRecommendation.created_at.desc())
        total = query.count()
        items = query.offset(offset).limit(limit).all()
        return total, items

    @staticmethod
    def get_recommendation(
        db: Session,
        user: User,
        recommendation_id: int,
    ) -> LabTestRecommendation:
        """Get one recommendation by ID (must belong to user)."""
        record = (
            db.query(LabTestRecommendation)
            .filter(
                LabTestRecommendation.id == recommendation_id,
                LabTestRecommendation.user_id == user.id,
            )
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lab test recommendation not found",
            )
        return record

    @staticmethod
    def delete_recommendation(
        db: Session,
        user: User,
        recommendation_id: int,
    ) -> None:
        """Delete a recommendation."""
        record = LabTestService.get_recommendation(db, user, recommendation_id)
        db.delete(record)
        db.commit()