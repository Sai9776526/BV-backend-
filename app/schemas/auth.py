from pydantic import BaseModel
from datetime import date
from typing import Optional

class SignupRequest(BaseModel):
    name: str
    dob: date
    email: Optional[str] = None
    phone: Optional[str] = None


class SigninRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None


class VerifyOTPRequest(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    otp: str


class AuthResponse(BaseModel):
    message: str
    access_token: Optional[str] = None
