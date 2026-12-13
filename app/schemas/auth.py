from pydantic import BaseModel, EmailStr, Field

from app.schemas.user import UserRead


class AuthRegister(BaseModel):
    """Information required to register a new account."""

    username: str = Field(
        ...,
        min_length=3,
        max_length=50
    )

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )


class AuthLogin(BaseModel):
    """Credentials required to log in."""

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )


class TokenResponse(BaseModel):
    """JWT response returned after successful authentication."""

    access_token: str

    token_type: str = "bearer"

    user: UserRead