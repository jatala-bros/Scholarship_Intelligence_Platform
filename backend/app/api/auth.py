from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.email import send_email
from app.core.rate_limit import check_rate_limit
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.security import create_access_token, create_email_token, decode_token, hash_password, verify_password
from app.models import StudentProfile, User
from app.schemas.auth import EmailTokenRequest, LoginRequest, PasswordResetConfirm, PasswordResetRequest, RegisterRequest, UserRead

router = APIRouter(prefix="/auth", tags=["Authentication"])
COOKIE_NAME = "sip_access"

def set_auth_cookie(response: Response, token: str):
    response.set_cookie(COOKIE_NAME, token, httponly=True, secure=settings.app_env == "production", samesite="lax", max_age=settings.access_token_minutes * 60, path="/")

@router.post("/register", response_model=dict, status_code=201)
def register(request: Request, payload: RegisterRequest, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(request, "register")
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=email, full_name=payload.full_name.strip(), password_hash=hash_password(payload.password))
    db.add(user); db.flush()
    db.add(StudentProfile(user_id=user.id)); db.commit(); db.refresh(user)
    verification = create_email_token(user.id, "verify_email")
    email_sent = send_email(user.email, "Verify your ScholarWise account", f"Hello {user.full_name},\n\nVerify your email by opening: {settings.frontend_url}/verify-email?token={verification}\n\nThis link expires in two hours.")
    result = {"message": "Account created. Verify your email before logging in.", "user": UserRead.model_validate(user).model_dump()}
    if settings.expose_dev_tokens and settings.app_env != "production":
        result["development_verification_token"] = verification
    result["verification_email_sent"] = email_sent
    return result

@router.post("/verify-email")
def verify_email(payload: EmailTokenRequest, db: Session = Depends(get_db)):
    user_id = decode_token(payload.token, "verify_email")
    user = db.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(status_code=400, detail="Verification token is invalid or expired")
    user.is_email_verified = True; db.commit()
    return {"message": "Email verified. You can now log in."}

@router.post("/login", response_model=dict)
def login(request: Request, payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(request, "login")
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account is disabled")
    if settings.require_email_verification and not user.is_email_verified:
        raise HTTPException(status_code=403, detail="Please verify your email before logging in")
    token = create_access_token(user.id); set_auth_cookie(response, token)
    return {"message": "Logged in successfully", "user": UserRead.model_validate(user).model_dump(), "access_token": token, "token_type": "bearer"}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"message": "Logged out"}

@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user

@router.post("/password-reset/request")
def request_password_reset(request: Request, payload: PasswordResetRequest, db: Session = Depends(get_db)):
    check_rate_limit(request, "password-reset")
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    result = {"message": "If the account exists, reset instructions will be sent."}
    if user:
        reset_token = create_email_token(user.id, "reset_password")
        email_sent = send_email(user.email, "Reset your ScholarWise password", f"Reset your password by opening: {settings.frontend_url}/reset-password?token={reset_token}\n\nThis link expires in two hours.")
        if settings.expose_dev_tokens and settings.app_env != "production":
            result["development_reset_token"] = reset_token
    return result

@router.post("/password-reset/confirm")
def confirm_password_reset(payload: PasswordResetConfirm, db: Session = Depends(get_db)):
    user_id = decode_token(payload.token, "reset_password")
    user = db.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(status_code=400, detail="Reset token is invalid or expired")
    user.password_hash = hash_password(payload.new_password); db.commit()
    return {"message": "Password updated. Please log in again."}