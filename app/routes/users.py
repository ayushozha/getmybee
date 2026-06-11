from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.exceptions import ConflictError
from app.repositories import users as user_repo
from app.schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserRead, status_code=201)
def create_user(payload: UserCreate, session: Session = Depends(get_session)):
    existing = user_repo.get_user_by_username(session, payload.username)
    if existing is not None:
        raise ConflictError("Username already exists.")
    return user_repo.create_user(session, username=payload.username)
