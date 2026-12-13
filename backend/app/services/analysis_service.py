"""
Analysis service - orchestrates AI calls + database persistence.
"""
import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.symptom_analysis import (
    Department,
    Severity,
    SymptomAnalysis,
    Urgency,
)
from app.models.user import Language, User
from app.schemas.analysis import SymptomAnalysisRequest
from app.services.ai_service import AIService
from app.utils.dependencies import get_current_user

logger = logging.getLogger(__name__)


class AnalysisService:
    """Service class for symptom analysis orchestration."""

    @staticmethod
    def _detect_department(
        symptoms: str,
        requested_department: Department,
        language: str,
        user: User,
    ) -> tuple[str, float]:
        """
        Determine the department for analysis.

        If requested_department is AUTO, asks AI to detect.
        Otherwise returns the requested department with confidence 1.0.
        """
        if requested_department != Department.AUTO:
            return requested_department.value, 1.0

        # Ask AI to detect department
        detection_prompt = f"""Analyze the following symptoms and determine which medical department is most relevant.

SYMPTOMS: {symptoms}

Choose ONLY ONE of these departments:
- general_medicine (for common illnesses, infections, gastrointestinal, respiratory, urinary, allergies, nutrition, etc.)
- cardiology (for heart-related symptoms, chest pain, palpitations, hypertension, etc.)

Respond ONLY with valid JSON (no markdown):
{{
  "department": "general_medicine",
  "confidence": 0.85,
  "reason": "brief reason"
}}"""

        try:
            response_text = AIService._call_gemini(detection_prompt)
            parsed = AIService._parse_json(response_text)
            dept = parsed.get("department", "general_medicine")
            confidence = float(parsed.get("confidence", 0.7))
            if dept not in ["general_medicine", "cardiology"]:
                dept = "general_medicine"
            return dept, confidence
        except Exception as e:
            logger.warning(f"Department detection failed: {e}. Defaulting to general_medicine")
            return "general_medicine", 0.5

    @staticmethod
    def _extract_user_context(user: User) -> dict:
        """Extract patient context from the user's profile for AI."""
        profile = user.profile
        if not profile:
            return {
                "age": None,
                "gender": None,
                "allergies": None,
                "chronic_conditions": None,
                "weight": None,
            }
        return {
            "age": profile.age,
            "gender": profile.gender.value if profile.gender else None,
            "allergies": profile.allergies,
            "chronic_conditions": profile.chronic_conditions,
            "weight": profile.weight_kg,
        }

    @staticmethod
    def analyze_symptoms(
        db: Session,
        user: User,
        request: SymptomAnalysisRequest,
    ) -> SymptomAnalysis:
        """
        Full symptom analysis flow:
        1. Check if it's a medical query (GUARDRAIL)
        2. Determine language (from request or user preference)
        3. Detect department if AUTO
        4. Get user context
        5. Call AI for analysis
        6. Save to database
        7. Return the record
        """
        
        # 1. GUARDRAIL: Check if the query is medical
        if not AIService.is_medical_query(request.symptoms):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="I am a medical AI assistant. Please describe your physical symptoms (e.g., 'I have a headache and fever').",
            )

          # 2. Language (will be auto-detected by AI if not provided)
        language_code = (
            request.language.value
            if request.language
            else "en" # Fallback, AI will override this
        )

        # 3. Department
        detected_dept, detection_confidence = AnalysisService._detect_department(
            symptoms=request.symptoms,
            requested_department=request.department,
            language=language_code,
            user=user,
        )

        # 4. User context
        context = AnalysisService._extract_user_context(user)

        # 5. Call AI for main analysis
        logger.info(
            f"Running AI symptom analysis for user={user.id}, dept={detected_dept}, lang={language_code}"
        )
        try:
            ai_result = AIService.analyze_symptoms(
                symptoms=request.symptoms,
                department=detected_dept,
                language=language_code,
                age=context.get("age"),
                gender=context.get("gender"),
                allergies=context.get("allergies"),
                chronic_conditions=context.get("chronic_conditions"),
            )
        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI service temporarily unavailable. Please try again.",
            )

        # 6. STRICT VALIDATION: Reject malformed AI output
        # If the AI returned an error dict, refuse to save it.
        if "error" in ai_result or not ai_result.get("severity_level"):
            logger.error(f"Invalid AI triage output: {ai_result}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="The AI returned an invalid medical assessment. Please try again.",
            )

        severity_str = ai_result.get("severity_level", "").lower()
        urgency_str = ai_result.get("urgency", "").lower()

        # Strict enum validation
        if severity_str not in ["mild", "moderate", "severe"]:
            logger.error(f"Invalid severity from AI: {severity_str}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="The AI returned an unrecognised severity level. Please try again.",
            )

        if urgency_str not in ["routine", "soon", "immediate"]:
            urgency_str = "immediate"  # Default to URGENT if invalid

        severity_enum = Severity(severity_str)
        urgency_enum = Urgency(urgency_str)

        # 7. Persist
        analysis = SymptomAnalysis(
            user_id=user.id,
            symptoms_text=request.symptoms,
            language=language_code,
            requested_department=request.department,
            detected_department=detected_dept,
            detection_confidence=detection_confidence,
            severity_level=severity_enum,
            urgency=urgency_enum,
            possible_conditions=ai_result.get("possible_conditions"),
            recommended_actions=ai_result.get("recommended_actions"),
            red_flags=ai_result.get("red_flags", []),
            disclaimer=ai_result.get("disclaimer"),
            raw_ai_response=ai_result,
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        logger.info(f"Analysis saved: id={analysis.id}")
        return analysis

    @staticmethod
    def list_user_analyses(
        db: Session,
        user: User,
        limit: int = 20,
        offset: int = 0,
        department: Optional[str] = None,
        severity: Optional[str] = None,
    ) -> tuple[int, list[SymptomAnalysis]]:
        """
        List all analyses for a user, newest first.
        """
        query = (
            db.query(SymptomAnalysis)
            .filter(SymptomAnalysis.user_id == user.id)
        )

        if department:
            query = query.filter(
                SymptomAnalysis.detected_department == department
            )

        if severity:
            query = query.filter(
                SymptomAnalysis.severity_level == severity
            )

        query = query.order_by(SymptomAnalysis.created_at.desc())

        total = query.count()
        items = query.offset(offset).limit(limit).all()
        return total, items

    @staticmethod
    def get_analysis(
        db: Session,
        user: User,
        analysis_id: int,
    ) -> SymptomAnalysis:
        """Get one analysis (must belong to user)."""
        analysis = (
            db.query(SymptomAnalysis)
            .filter(
                SymptomAnalysis.id == analysis_id,
                SymptomAnalysis.user_id == user.id,
            )
            .first()
        )
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found",
            )
        return analysis

    @staticmethod
    def delete_analysis(
        db: Session,
        user: User,
        analysis_id: int,
    ) -> None:
        """Delete an analysis (must belong to user)."""
        analysis = AnalysisService.get_analysis(db, user, analysis_id)
        db.delete(analysis)
        db.commit()

    @staticmethod
    def get_user_statistics(db: Session, user: User) -> dict:
        """Get statistics about user's analyses."""
        from sqlalchemy import func

        total = (
            db.query(func.count(SymptomAnalysis.id))
            .filter(SymptomAnalysis.user_id == user.id)
            .scalar()
        ) or 0

        by_department_rows = (
            db.query(
                SymptomAnalysis.detected_department,
                func.count(SymptomAnalysis.id),
            )
            .filter(SymptomAnalysis.user_id == user.id)
            .group_by(SymptomAnalysis.detected_department)
            .all()
        )
        by_department = {
            (k.value if hasattr(k, "value") else k): v
            for k, v in by_department_rows
            if k is not None
        }

        by_severity_rows = (
            db.query(
                SymptomAnalysis.severity_level,
                func.count(SymptomAnalysis.id),
            )
            .filter(SymptomAnalysis.user_id == user.id)
            .group_by(SymptomAnalysis.severity_level)
            .all()
        )
        by_severity = {
            (k.value if hasattr(k, "value") else k): v
            for k, v in by_severity_rows
            if k is not None
        }

        return {
            "total_analyses": total,
            "by_department": by_department,
            "by_severity": by_severity,
        }