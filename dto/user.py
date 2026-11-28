from pydantic import BaseModel, Field

from models.user import UserRole


class UserPublic(BaseModel):
    id: int
    username: str
    role: UserRole
    is_blocked: bool


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=8, max_length=20)


class BlockUserRequest(BaseModel):
    is_blocked: bool
