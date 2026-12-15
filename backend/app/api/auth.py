
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session
from pydantic import BaseModel,Field

from ..db.database import get_db
from ..models.users import User
from ..schemas.auth import LoginRequest, SignupRequest, UserResponse
from ..core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

bearer_scheme = HTTPBearer()

class ProfileUpdateRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)

def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials,
        Depends(bearer_scheme),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, ValueError, TypeError, KeyError):
        raise unauthorized

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise unauthorized

    return user


@router.post("/signup", response_model=UserResponse, status_code=201)
def signup(
    data: SignupRequest,
    db: Annotated[Session, Depends(get_db)],
):
    email = str(data.email).strip().lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists",
        )

    user = User(
        email=email,
        full_name=data.full_name.strip() if data.full_name else None,
        password_hash=hash_password(data.password),
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not create account. The email may already be registered.",
        )

    return user


@router.post("/login")
def login(
    data: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
):
    email = str(data.email).strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if (
        user is None
        or not user.is_active
        or not verify_password(data.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
    }


@router.get("/me", response_model=UserResponse)
def get_profile(
    current_user: Annotated[User, Depends(get_current_user)],
):
    return current_user

@router.patch("/me", response_model=UserResponse)
def update_profile(
    data: ProfileUpdateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    full_name = data.full_name.strip()

    if not full_name:
        raise HTTPException(
            status_code=422,
            detail="Display name cannot be empty",
        )

    current_user.full_name = full_name

    db.commit()
    db.refresh(current_user)

    return current_user