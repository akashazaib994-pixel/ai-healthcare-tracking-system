"""
User and patient profile routes - protected endpoints.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.patient_profile import (
    PatientProfileResponse,
    PatientProfileUpdateRequest,
)
from app.schemas.user import (
    PasswordChangeRequest,
    UserResponse,
    UserUpdateRequest,
)
from app.services.user_service import UserService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user info",
)
def get_me(current_user: User = Depends(get_current_user)):
    """Get the currently authenticated user's basic info."""
    return UserResponse.model_validate(current_user)


@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user info",
)
def update_me(
    data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the current user's name and preferred language."""
    user = UserService.update_user(db, current_user, data)
    return UserResponse.model_validate(user)


@router.post(
    "/me/change-password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Change current user password",
)
def change_password(
    data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Change the current user's password."""
    UserService.change_password(
        db,
        current_user,
        current_password=data.current_password,
        new_password=data.new_password,
    )


@router.get(
    "/me/profile",
    response_model=PatientProfileResponse,
    summary="Get current user's medical profile",
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the current user's full medical profile."""
    profile = UserService.get_profile(db, current_user)
    return PatientProfileResponse.model_validate(profile)


@router.put(
    "/me/profile",
    response_model=PatientProfileResponse,
    summary="Update current user's medical profile",
)
def update_my_profile(
    data: PatientProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the current user's medical profile."""
    profile = UserService.update_profile(db, current_user, data)
    return PatientProfileResponse.model_validate(profile)