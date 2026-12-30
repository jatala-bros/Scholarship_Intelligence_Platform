from pydantic import BaseModel, EmailStr, Field
from app.schemas.common import ORMModel

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=10, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str | None = None
    token_type: str = "bearer"

class EmailTokenRequest(BaseModel):
    token: str

class PasswordResetRequest(BaseModel):
    email: EmailStr
    token: str | None = None

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(min_length=10, max_length=128)

class UserRead(ORMModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    is_email_verified: bool