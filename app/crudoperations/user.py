from sqlalchemy.orm import Session
from app.models.user import User
from datetime import date

def get_user_by_email_or_phone(db: Session, email: str = None, phone: str = None):
    query = db.query(User)
    if email:
        return query.filter(User.email == email).first()
    if phone:
        return query.filter(User.phone == phone).first()
    return None


def create_user(
    db: Session,
    name: str,
    dob: date,
    email: str = None,
    phone: str = None
):
    user = User(
        name=name,
        dob=dob,
        email=email,
        phone=phone,
        is_verified=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
