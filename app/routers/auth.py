from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.auth import (
    SignupRequest,
    SigninRequest,
    VerifyOTPRequest,
    AuthResponse,
)
from app.crudoperations.user import (
    get_user_by_email_or_phone,
    create_user,
)
from app.crudoperations.otp import create_otp, verify_otp
from app.core.sms import send_sms_otp

from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


# =========================
# SIGN UP (NEW USER)
# =========================
@router.post("/signup", response_model=AuthResponse)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    if not data.email and not data.phone:
        raise HTTPException(
            status_code=400,
            detail="Email or phone is required"
        )

    existing_user = get_user_by_email_or_phone(
        db, data.email, data.phone
    )
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already exists. Please sign in."
        )

    user = create_user(
        db=db,
        name=data.name,
        dob=data.dob,
        email=data.email,
        phone=data.phone
    )

    otp = create_otp(db, user.id)

    if data.phone:
        send_sms_otp(data.phone, otp)

    return {
        "message": "OTP sent for signup verification"
    }


# =========================
# SIGN IN (EXISTING USER)
# =========================
@router.post("/signin", response_model=AuthResponse)
def signin(data: SigninRequest, db: Session = Depends(get_db)):
    if not data.email and not data.phone:
        raise HTTPException(
            status_code=400,
            detail="Email or phone is required"
        )

    user = get_user_by_email_or_phone(
        db, data.email, data.phone
    )
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found. Please sign up."
        )

    otp = create_otp(db, user.id)

    if data.phone:
        send_sms_otp(data.phone, otp)

    return {
        "message": "OTP sent for login"
    }


# =========================
# VERIFY OTP (COMMON)
# =========================
@router.post("/verify-otp", response_model=AuthResponse)
def verify_user_otp(
    data: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    if not data.email and not data.phone:
        raise HTTPException(
            status_code=400,
            detail="Email or phone is required"
        )

    user = get_user_by_email_or_phone(
        db, data.email, data.phone
    )
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    is_valid = verify_otp(db, user.id, data.otp)
    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OTP"
        )

    if not user.is_verified:
        user.is_verified = True
        db.commit()

    access_token = create_access_token(user.id)

    return {
        "message": "OTP verified successfully",
        "access_token": access_token
    }
