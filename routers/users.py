import secrets

from fastapi import APIRouter, HTTPException, Response, status
from sqlmodel import select

from auth import password_hash, setup_access_token
from config import SessionDep
from dto.login import LoginRequest, SignupRequest
from models.user import User

router = APIRouter()


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(
        response: Response,
        data: SignupRequest,
        session: SessionDep,
):
    statement = select(User).where(User.username == data.username)
    user = session.exec(statement).first()
    if user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="username already in use",
        )

    password = secrets.token_urlsafe(12)

    user = User(username=data.username, password_hash=password_hash.hash(password))

    session.add(user)
    session.commit()
    session.refresh(user)

    setup_access_token(response, user)

    return {"password": password}


@router.post("/login")
def login(
        response: Response,
        data: LoginRequest,
        session: SessionDep,
):
    statement = select(User).where(User.username == data.username)
    user = session.exec(statement).first()
    if not user or not password_hash.verify(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    if user.is_blocked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is blocked",
        )

    setup_access_token(response, user)

    return {}
