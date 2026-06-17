# app/schemas/auth.py
import secrets
from datetime import datetime, timedelta

from app.models.email_verification import EmailVerificationToken

from app.models.password_reset import (
    PasswordResetToken
)

from app.services.email_service import (
    send_verification_email,
    send_password_reset_email,
)
from pydantic import BaseModel, EmailStr, ConfigDict,field_validator
import uuid


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: str = "student"

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        if len(value) < 8:
            raise ValueError(
                "Password must be at least 8 characters"
            )

        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: str

    model_config = ConfigDict(
        from_attributes=True
    )

class GoogleLoginRequest(BaseModel):
    credential: str
class VerifyEmailRequest(BaseModel):
    token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class VerifyEmailRequest(BaseModel):
    token: str

class ResendVerificationRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value: str):
        if len(value) < 8:
            raise ValueError(
                "Password must be at least 8 characters"
            )

        return value
    