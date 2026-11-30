from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import get_db
from .models import UserDB
from .security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

DbSession = Annotated[Session, Depends(get_db)]
bearer_scheme = HTTPBearer()


class UserCredentials(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", status_code=201)
def register(user: UserCredentials, db: DbSession):
    email = user.email.strip().lower()

    if "@" not in email:
        raise HTTPException(
            status_code=422, detail="Invalid email address"
        )

    existing_user = db.scalar(
        select(UserDB).where(UserDB.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409, detail="Email already registered"
        )

    new_user = UserDB(
        email=email,
        hashed_password=hash_password(user.password),
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Email already registered"
        ) from None

    return {"message": "Account created successfully"}


@router.post("/login", response_model=Token)
def login(user: UserCredentials, db: DbSession):
    email = user.email.strip().lower()

    existing_user = db.scalar(
        select(UserDB).where(UserDB.email == email)
    )

    if not existing_user or not verify_password(
        user.password, existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401, detail="Invalid email or password"
        )

    return Token(
        access_token=create_access_token(existing_user.id)
    )


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials, Depends(bearer_scheme)
    ],
    db: DbSession,
) -> UserDB:
    try:
        user_id = decode_access_token(credentials.credentials)
    except (InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=401, detail="Invalid or expired token"
        ) from None

    user = db.get(UserDB, user_id)

    if user is None:
        raise HTTPException(
            status_code=401, detail="User not found"
        )

    return user