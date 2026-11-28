import secrets

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import select

from auth import COOKIE_NAME, CurrentUser, password_hash, require_admin, setup_access_token
from config import SessionDep
from dto.login import LoginRequest, SignupRequest
from dto.user import BlockUserRequest, ChangePasswordRequest, UserPublic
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


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME)
    return {}


@router.get("/me", response_model=UserPublic)
def me(user: CurrentUser):
    return user


@router.patch("/me/password")
def change_password(
        data: ChangePasswordRequest,
        user: CurrentUser,
        session: SessionDep,
):
    if not password_hash.verify(data.old_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
        )

    user.password_hash = password_hash.hash(data.new_password)
    session.add(user)
    session.commit()

    return {}


@router.get("/users", response_model=list[UserPublic], dependencies=[Depends(require_admin)])
def list_users(session: SessionDep):
    return session.exec(select(User)).all()


@router.patch("/users/{user_id}", response_model=UserPublic, dependencies=[Depends(require_admin)])
def block_user(user_id: int, data: BlockUserRequest, session: SessionDep):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user.is_blocked = data.is_blocked
    session.add(user)
    session.commit()
    session.refresh(user)

    return user
