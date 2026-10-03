"""
Authentication routes - registration, login, token refresh.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db

from app.schemas.user import (
    AuthResponse,
    TokenRefreshRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.services.auth_service import AuthService
from app.utils.security import decode_token, create_access_token
from jose import JWTError

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(
    data: UserRegisterRequest,
    db: Session = Depends(get_db),
):
    """
    Register a new user with email/phone and password.

    - **email**: Optional (required if phone not provided)
    - **phone**: Optional (required if email not provided)
    - **password**: Minimum 8 characters, must contain letters and digits
    - **full_name**: User's full name
    - **preferred_language**: en, ur, or roman_ur

    Returns the newly created user and JWT tokens.
    """
    user = AuthService.register_user(db, data)
    tokens = AuthService.generate_tokens(user)

    return AuthResponse(
        user=UserResponse.model_validate(user),
        **tokens,
    )


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Login with email/phone and password",
)
def login(
    data: UserLoginRequest,
    db: Session = Depends(get_db),
):
    """
    Login using email or phone + password.

    Returns user data and JWT tokens.
    """
    user = AuthService.authenticate_user(
        db,
        password=data.password,
        email=data.email,
        phone=data.phone,
    )
    tokens = AuthService.generate_tokens(user)

    return AuthResponse(
        user=UserResponse.model_validate(user),
        **tokens,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
)
def refresh_token(data: TokenRefreshRequest):
    """
    Get a new access token using a valid refresh token.
    """
    try:
        payload = decode_token(data.refresh_token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    new_access_token = create_access_token(subject=user_id)

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=data.refresh_token,  # reuse same refresh token
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )