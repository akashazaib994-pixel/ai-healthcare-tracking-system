"""
Medicine recommendation service.
"""
import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.medicine import MedicineRecommendation
from app.models.symptom_analysis import Department, SymptomAnalysis
from app.models.user import User
from app.schemas.medicine import MedicineRecommendationRequest
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


class MedicineService:
    """Service for medicine recommendation logic."""

    @staticmethod
    def _extract_user_context(user: User) -> dict:
        """Extract patient context (age, gender, weight, allergies) from profile."""
        profile = user.profile
        if not profile:
            return {
                "age": None,
                "gender": None,
                "weight": None,
                "allergies": None,
                "current_medications": None,
            }
        return {
            "age": profile.age,
            "gender": profile.gender.value if profile.gender else None,
            "weight": profile.weight_kg,
            "allergies": profile.allergies,
            "current_medications": profile.current_medications,
        }

    @staticmethod
    def recommend_medicines(
        db: Session,
        user: User,
        request: MedicineRecommendationRequest,
    ) -> MedicineRecommendation:
        """
        Full flow:
        1. Determine language
        2. Validate linked analysis (SECURITY)
        3. Determine department
        4. Extract patient context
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

        # 2. Department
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

        # 3. Patient context (CRITICAL: allergies!)
        context = MedicineService._extract_user_context(user)

        # 4. Call AI
        logger.info(
            f"Recommending medicines: user={user.id}, dept={department_code}, "
            f"lang={language_code}, has_allergies={bool(context.get('allergies'))}"
        )
        try:
            ai_result = AIService.recommend_medicines(
                condition=request.condition,
                symptoms=request.symptoms,
                language=language_code,
                age=context.get("age"),
                gender=context.get("gender"),
                weight=context.get("weight"),
                allergies=context.get("allergies"),
                current_medications=context.get("current_medications"),
            )
        except Exception as e:
            logger.error(f"AI medicine recommendation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI service temporarily unavailable. Please try again.",
            )

        # 5. Save
        record = MedicineRecommendation(
            user_id=user.id,
            symptom_analysis_id=request.symptom_analysis_id,
            condition=request.condition,
            symptoms_text=request.symptoms,
            department=Department(department_code),
            language=language_code,
            allergies_snapshot=context.get("allergies"),
            weight_kg_snapshot=str(context.get("weight")) if context.get("weight") else None,
            age_snapshot=context.get("age"),
            medicines=ai_result.get("medicines"),
            safety_notes=ai_result.get("safety_notes"),
            disclaimer=ai_result.get("disclaimer"),
            raw_ai_response=ai_result,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        logger.info(f"Medicine recommendation saved: id={record.id}")
        return record

    @staticmethod
    def list_user_recommendations(
        db: Session,
        user: User,
        limit: int = 20,
        offset: int = 0,
        department: Optional[str] = None,
    ) -> tuple[int, list[MedicineRecommendation]]:
        """List all medicine recommendations for a user."""
        query = (
            db.query(MedicineRecommendation)
            .filter(MedicineRecommendation.user_id == user.id)
        )
        if department:
            query = query.filter(MedicineRecommendation.department == department)

        query = query.order_by(MedicineRecommendation.created_at.desc())
        total = query.count()
        items = query.offset(offset).limit(limit).all()
        return total, items

    @staticmethod
    def get_recommendation(
        db: Session,
        user: User,
        recommendation_id: int,
    ) -> MedicineRecommendation:
        """Get one medicine recommendation by ID (must belong to user)."""
        record = (
            db.query(MedicineRecommendation)
            .filter(
                MedicineRecommendation.id == recommendation_id,
                MedicineRecommendation.user_id == user.id,
            )
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Medicine recommendation not found",
            )
        return record

    @staticmethod
    def delete_recommendation(
        db: Session,
        user: User,
        recommendation_id: int,
    ) -> None:
        """Delete a medicine recommendation."""
        record = MedicineService.get_recommendation(db, user, recommendation_id)
        db.delete(record)
        db.commit()