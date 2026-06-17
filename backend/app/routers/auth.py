# app/routers/auth.py
from app.schemas.auth import VerifyEmailRequest
from app.models.email_verification import EmailVerificationToken
import uuid
from google.oauth2 import id_token
from google.auth.transport import requests
from app.config import settings
from app.schemas.auth import GoogleLoginRequest
import secrets
from datetime import datetime, timedelta

from app.utils.email_validator import (
    validate_email_domain
)

from app.models.password_reset import (
    PasswordResetToken
)

from app.services.email_service import (
    send_verification_email,
    send_password_reset_email,
     send_welcome_email,
)

from app.models.email_verification import (
    EmailVerificationToken
)

from app.services.email_service import (
    send_verification_email
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    GoogleLoginRequest,
    VerifyEmailRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    ResendVerificationRequest,
)


from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    validate_access_token,
)

router = APIRouter(tags=["auth"])

security = HTTPBearer()


@router.post("/register")
async def register(
    body: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(
            User.email == body.email
        )
    )

    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )
    
    
    if not validate_email_domain(
    body.email
):
        raise HTTPException(
            status_code=400,
            detail="Invalid email domain"
    )

    user = User(
        email=body.email,
        password_hash=hash_password(
            body.password
        ),
        full_name=body.full_name,
        role=body.role,
        provider="local",
        is_verified=False,
    )

    db.add(user)

    await db.flush()
    await db.commit()
    await db.refresh(user)

    verification_token = (
        secrets.token_urlsafe(64)
    )

    token_record = EmailVerificationToken(
        user_id=user.id,
        token=verification_token,
        expires_at=(
            datetime.utcnow()
            + timedelta(hours=24)
        )
    )

    db.add(token_record)

    await db.commit()

    verification_url = (
        f"{settings.FRONTEND_URL}"
        f"/verify-email"
        f"?token={verification_token}"
    )

    try:
        send_verification_email(
            user.email,
            verification_url
        )
        print("EMAIL SENT")
    except Exception as e:
        print("EMAIL ERROR:", e)
        raise
    return {
        "message":
        "Verification email sent"
    }


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    body: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(
            User.email == body.email
        )
    )

    user = result.scalar_one_or_none()
    if user.provider == "local" and not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email"
    )

    if user.provider == "local" and not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email"
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
    )

    if user.provider == "google":
        raise HTTPException(
            status_code=400,
            detail="Use Google Login"
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
        )

    if not verify_password(
        body.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
        )

    access_token = create_access_token(
        {
            "sub": str(user.id)
        }
    )

    refresh_token = create_refresh_token(
        {
            "sub": str(user.id)
        }
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_me(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    ),
    db: AsyncSession = Depends(get_db),
):
    try:
        payload = validate_access_token(
            credentials.credentials
        )

        user_id = uuid.UUID(
            payload.get("sub")
        )

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    result = await db.execute(
        select(User).where(
            User.id == user_id
        )
    )

    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return UserResponse.model_validate(
        user
    )
@router.post(
    "/google",
    response_model=TokenResponse
)
async def google_login(
    body: GoogleLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=500,
            detail="Google auth not configured"
    ) 
    try:
        payload = id_token.verify_oauth2_token(
            body.credential,
            requests.Request(),
            settings.GOOGLE_CLIENT_ID
        )

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid Google token"
        )

    email = payload.get("email")
    google_id = payload.get("sub")
    full_name = payload.get("name")

    result = await db.execute(
        select(User).where(
            User.email == email
        )
    )

    user = result.scalar_one_or_none()

    if not user:

        user = User(
            email=email,
            full_name=full_name,
            password_hash=None,
            provider="google",
            google_id=google_id,
            is_verified=True,
            role="student"
        )

        db.add(user)

        await db.flush()
        await db.commit()
        await db.refresh(user)

    else:

        if user.provider == "local":
            raise HTTPException(
                status_code=400,
                detail=(
                    "Email already registered "
                    "with password login"
                )
            )

    access_token = create_access_token(
        {
            "sub": str(user.id)
        }
    )

    refresh_token = create_refresh_token(
        {
            "sub": str(user.id)
        }
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )
@router.post("/verify-email")
async def verify_email(
    body: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(EmailVerificationToken).where(
            EmailVerificationToken.token == body.token
        )
    )

    token_record = result.scalar_one_or_none()

    if not token_record:
        raise HTTPException(
            status_code=400,
            detail="Invalid token"
        )

    if token_record.used:
        raise HTTPException(
            status_code=400,
            detail="Token already used"
        )

    if token_record.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=400,
            detail="Token expired"
        )

    result = await db.execute(
        select(User).where(
            User.id == token_record.user_id
        )
    )

    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user.is_verified = True
    token_record.used = True
    send_welcome_email(
    user.email,
    user.full_name
)


    await db.commit()

    return {
        "message": "Email verified successfully"
    }
@router.post("/forgot-password")
async def forgot_password(
    body: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(
            User.email == body.email
        )
    )

    user = result.scalar_one_or_none()

    if not user:
        return {
            "message":
            "If the email exists, a reset link has been sent"
        }

    reset_token = (
        secrets.token_urlsafe(64)
    )

    token_record = PasswordResetToken(
        user_id=user.id,
        token=reset_token,
        expires_at=(
            datetime.utcnow()
            + timedelta(hours=1)
        )
    )

    db.add(token_record)

    await db.commit()

    reset_url = (
        f"{settings.FRONTEND_URL}"
        f"/reset-password"
        f"?token={reset_token}"
    )

    send_password_reset_email(
        user.email,
        reset_url
    )

    return {
        "message":
        "If the email exists, a reset link has been sent"
    }
@router.post("/reset-password")
async def reset_password(
    body: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token
            == body.token
        )
    )

    token_record = (
        result.scalar_one_or_none()
    )

    if not token_record:
        raise HTTPException(
            status_code=400,
            detail="Invalid token"
        )

    if token_record.used:
        raise HTTPException(
            status_code=400,
            detail="Token already used"
        )

    if token_record.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=400,
            detail="Token expired"
        )

    result = await db.execute(
        select(User).where(
            User.id == token_record.user_id
        )
    )

    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user.password_hash = hash_password(
        body.new_password
    )

    token_record.used = True

    await db.commit()

    return {
        "message":
        "Password reset successfully"
    }

@router.post("/resend-verification")
async def resend_verification(
    body: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(
            User.email == body.email
        )
    )

    user = result.scalar_one_or_none()

    if not user:
        return {
            "message":
            "If the account exists, an email has been sent"
        }

    if user.is_verified:
        return {
            "message":
            "Account already verified"
        }

    old_tokens = await db.execute(
        select(EmailVerificationToken).where(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.used == False
        )
    )

    for token in old_tokens.scalars().all():
        token.used = True

    verification_token = (
        secrets.token_urlsafe(64)
    )

    token_record = EmailVerificationToken(
        user_id=user.id,
        token=verification_token,
        expires_at=(
            datetime.utcnow()
            + timedelta(hours=24)
        )
    )

    db.add(token_record)

    await db.commit()

    verification_url = (
        f"{settings.FRONTEND_URL}"
        f"/verify-email"
        f"?token={verification_token}"
    )

    send_verification_email(
        user.email,
        verification_url
    )

    return {
        "message":
        "Verification email sent"
    }
