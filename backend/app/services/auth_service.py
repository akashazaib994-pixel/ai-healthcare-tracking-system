"""
Authentication service - business logic for user registration, login, etc.
"""
from datetime import timedelta
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.patient_profile import PatientProfile
from app.models.user import User
from app.schemas.user import UserRegisterRequest
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)


class AuthService:
    """Service class for authentication operations."""

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get a user by email."""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_phone(db: Session, phone: str) -> Optional[User]:
        """Get a user by phone."""
        return db.query(User).filter(User.phone == phone).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get a user by ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def register_user(db: Session, data: UserRegisterRequest) -> User:
        """
        Register a new user.

        Args:
            db: Database session
            data: Registration data

        Returns:
            The newly created User object

        Raises:
            HTTPException: If email/phone already exists
        """
        # Check for duplicate email
        if data.email:
            existing = AuthService.get_user_by_email(db, data.email)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered",
                )

        # Check for duplicate phone
        if data.phone:
            existing = AuthService.get_user_by_phone(db, data.phone)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Phone number already registered",
                )

        # Create user
        user = User(
            email=data.email,
            phone=data.phone,
            password_hash=hash_password(data.password),
            full_name=data.full_name,
            preferred_language=data.preferred_language,
            is_active=True,
            is_verified=False,
        )
        db.add(user)
        db.flush()  # Get user.id without committing

        # Create empty patient profile linked to user
        profile = PatientProfile(user_id=user.id)
        db.add(profile)

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate_user(
        db: Session,
        password: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> User:
        """
        Authenticate a user by email or phone + password.

        Raises:
            HTTPException: If credentials are invalid
        """
        user = None
        if email:
            user = AuthService.get_user_by_email(db, email)
        elif phone:
            user = AuthService.get_user_by_phone(db, phone)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        if not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated",
            )

        return user

    @staticmethod
    def generate_tokens(user: User) -> dict:
        """Generate access + refresh tokens for a user."""
        access_token = create_access_token(
            subject=user.id,
            additional_claims={
                "email": user.email,
                "role": user.role.value if hasattr(user.role, "value") else str(user.role),
            },
        )
        refresh_token = create_refresh_token(subject=user.id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }