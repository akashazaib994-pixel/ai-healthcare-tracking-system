"""
User and patient profile service - business logic.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.patient_profile import PatientProfile
from app.models.user import User
from app.schemas.patient_profile import PatientProfileUpdateRequest
from app.schemas.user import UserUpdateRequest


class UserService:
    """Service for user profile operations."""

    @staticmethod
    def get_profile(db: Session, user: User) -> PatientProfile:
        """
        Get the patient profile for the given user.
        Creates one if it doesn't exist.
        """
        profile = (
            db.query(PatientProfile)
            .filter(PatientProfile.user_id == user.id)
            .first()
        )
        if not profile:
            profile = PatientProfile(user_id=user.id)
            db.add(profile)
            db.commit()
            db.refresh(profile)
        return profile

    @staticmethod
    def update_user(
        db: Session,
        user: User,
        data: UserUpdateRequest,
    ) -> User:
        """Update the user's basic info."""
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.preferred_language is not None:
            user.preferred_language = data.preferred_language

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def update_profile(
        db: Session,
        user: User,
        data: PatientProfileUpdateRequest,
    ) -> PatientProfile:
        """Update the patient medical profile."""
        profile = UserService.get_profile(db, user)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(profile, field, value)

        db.commit()
        db.refresh(profile)
        return profile

    @staticmethod
    def change_password(
        db: Session,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        """Change the user's password after verifying the current one."""
        from app.utils.security import hash_password, verify_password

        if not verify_password(current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect",
            )

        user.password_hash = hash_password(new_password)
        db.commit()