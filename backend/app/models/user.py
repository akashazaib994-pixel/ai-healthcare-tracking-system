"""
User model for authentication and basic profile.
"""
import enum

from sqlalchemy import Boolean, Column, Enum as SQLEnum, String
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class UserRole(str, enum.Enum):
    """User roles in the system."""
    USER = "user"
    ADMIN = "admin"


class Language(str, enum.Enum):
    """Supported languages."""
    ENGLISH = "en"
    URDU = "ur"
    ROMAN_URDU = "roman_ur"


class User(BaseModel):
    """
    User model for authentication.

    Stores basic login credentials and account information.
    Medical profile is stored separately in PatientProfile.
    """
    __tablename__ = "users"

    # Authentication
    email = Column(String(255), unique=True, index=True, nullable=True)
    phone = Column(String(20), unique=True, index=True, nullable=True)
    password_hash = Column(String(255), nullable=False)

    # Basic Info
    full_name = Column(String(255), nullable=False)
    preferred_language = Column(
        SQLEnum(Language, native_enum=False, length=20),
        default=Language.ENGLISH,
        nullable=False,
    )

    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    role = Column(
        SQLEnum(UserRole, native_enum=False, length=20),
        default=UserRole.USER,
        nullable=False,
    )

    # Relationships
    profile = relationship(
        "PatientProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    symptom_analyses = relationship(
        "SymptomAnalysis",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    lab_test_recommendations = relationship(
        "LabTestRecommendation",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    medicine_recommendations = relationship(
        "MedicineRecommendation",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    medical_reports = relationship(
        "MedicalReport",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, name={self.full_name})>"