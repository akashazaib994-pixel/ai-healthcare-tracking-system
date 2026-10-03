"""
Patient profile Pydantic schemas.
"""
from typing import Optional

from pydantic import BaseModel, Field

from app.models.patient_profile import BloodGroup, Gender


class PatientProfileUpdateRequest(BaseModel):
    """Schema for updating a patient profile."""
    date_of_birth: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    age: Optional[int] = Field(None, ge=0, le=150)
    gender: Optional[Gender] = None
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    blood_group: Optional[BloodGroup] = None

    allergies: Optional[str] = None
    chronic_conditions: Optional[str] = None
    current_medications: Optional[str] = None
    medical_history: Optional[str] = None
    family_history: Optional[str] = None

    smoking: Optional[str] = None
    alcohol: Optional[str] = None
    exercise_frequency: Optional[str] = None

    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relation: Optional[str] = None


class PatientProfileResponse(BaseModel):
    """Schema for returning patient profile data."""
    id: int
    user_id: int
    date_of_birth: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[Gender] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    blood_group: Optional[BloodGroup] = None

    allergies: Optional[str] = None
    chronic_conditions: Optional[str] = None
    current_medications: Optional[str] = None
    medical_history: Optional[str] = None
    family_history: Optional[str] = None

    smoking: Optional[str] = None
    alcohol: Optional[str] = None
    exercise_frequency: Optional[str] = None

    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relation: Optional[str] = None

    model_config = {"from_attributes": True}
    