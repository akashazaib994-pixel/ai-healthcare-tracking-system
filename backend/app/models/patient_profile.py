"""
Patient profile model with medical information.
"""
import enum

from sqlalchemy import (
    Column,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Gender(str, enum.Enum):
    """Gender options."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class BloodGroup(str, enum.Enum):
    """Blood group options."""
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"


class PatientProfile(BaseModel):
    """
    Patient medical profile.

    Contains medical information used for AI analysis context.
    One-to-one relationship with User.
    """
    __tablename__ = "patient_profiles"

    # Foreign key
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # Demographics
    date_of_birth = Column(String(10), nullable=True)  # YYYY-MM-DD
    age = Column(Integer, nullable=True)
    gender = Column(SQLEnum(Gender, native_enum=False, length=20), nullable=True)
    weight_kg = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    blood_group = Column(
        SQLEnum(BloodGroup, native_enum=False, length=20), nullable=True
    )

    # Medical Info
    allergies = Column(Text, nullable=True)
    chronic_conditions = Column(Text, nullable=True)
    current_medications = Column(Text, nullable=True)
    medical_history = Column(Text, nullable=True)
    family_history = Column(Text, nullable=True)

    # Lifestyle
    smoking = Column(String(50), nullable=True)
    alcohol = Column(String(50), nullable=True)
    exercise_frequency = Column(String(50), nullable=True)

    # Emergency Contact
    emergency_contact_name = Column(String(255), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)
    emergency_contact_relation = Column(String(100), nullable=True)

    # Relationship
    user = relationship("User", back_populates="profile")

    def __repr__(self) -> str:
        return f"<PatientProfile(user_id={self.user_id}, age={self.age})>"