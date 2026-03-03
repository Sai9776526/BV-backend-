from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

from app.models.otp import OTPVerification


def generate_otp():
    return str(random.randint(100000, 999999))


def create_otp(db: Session, user_id):
    otp = generate_otp()
    expires_at = datetime.utcnow() + timedelta(minutes=5)

    record = OTPVerification(
        user_id=user_id,
        otp_code=otp,
        expires_at=expires_at
    )

    db.add(record)
    db.commit()
    return otp


def verify_otp(db: Session, user_id, otp: str):
    record = (
        db.query(OTPVerification)
        .filter(
            OTPVerification.user_id == user_id,
            OTPVerification.otp_code == otp,
            OTPVerification.verified == False
        )
        .order_by(OTPVerification.created_at.desc())
        .first()
    )

    if not record:
        return False

    if record.expires_at < datetime.utcnow():
        return False

    record.verified = True
    db.commit()
    return True
