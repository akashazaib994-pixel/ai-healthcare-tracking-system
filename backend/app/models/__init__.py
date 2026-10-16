"""
Models package - import all models here for Alembic to discover them.
"""
from app.models.base import BaseModel, TimestampMixin
from app.models.lab_test import LabTestRecommendation
from app.models.medical_report import MedicalReport, ReportStatus, ReportType
from app.models.medicine import MedicineRecommendation
from app.models.patient_profile import BloodGroup, Gender, PatientProfile
from app.models.symptom_analysis import (
    Department,
    Severity,
    SymptomAnalysis,
    Urgency,
)
from app.models.user import Language, User, UserRole

__all__ = [
    "BaseModel",
    "TimestampMixin",
    "User",
    "UserRole",
    "Language",
    "PatientProfile",
    "Gender",
    "BloodGroup",
    "SymptomAnalysis",
    "Department",
    "Severity",
    "Urgency",
    "LabTestRecommendation",
    "MedicineRecommendation",
    "MedicalReport",
    "ReportType",
    "ReportStatus",
]