from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import User
from app.schemas.auth import AuthLogin, AuthRegister, TokenResponse
from app.schemas.user import UserRead
from app.security.password import hash_password, verify_password
from app.security.tokens import create_access_token, decode_access_token


# Configure the authentication router
router = APIRouter(tags=["Authentication"])

# Require a Bearer token for protected endpoints.
bearer_scheme = HTTPBearer(auto_error=False)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: AuthRegister,
    db: Session = Depends(get_db)
):
    """Register a new user and return a JWT access token."""

    # Check whether the username or email is already registered.
    existing_user = db.query(User).filter(
        (User.username == user_data.username) |
        (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists."
        )

    # Hash the password before storing it.
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists."
        )

    # Generate a JWT for the newly registered user.
    access_token = create_access_token(new_user.id)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserRead.model_validate(new_user)
    )


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    login_data: AuthLogin,
    db: Session = Depends(get_db)
):
    """Authenticate a user and return a JWT access token."""

    # Find the user by email.
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    # Verify the submitted password against the stored Argon2 hash.
    if (
        user is None
        or not user.password_hash
        or not verify_password(
            login_data.password,
            user.password_hash
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    # Generate a JWT for the authenticated user.
    access_token = create_access_token(user.id)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserRead.model_validate(user)
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
):
    """Validate a JWT and retrieve the authenticated user."""

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token is required.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


@router.get(
    "/me",
    response_model=UserRead
)
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    """Return the profile of the authenticated user."""

    return current_user