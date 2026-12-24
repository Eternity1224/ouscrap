from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models.user import User
from app.schemas.user import UserCreate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user_in: UserCreate):
    if get_user_by_email(db, user_in.email):
        return None
    first_account = db.query(User).count() == 0
    db_user = User(
        email=user_in.email,
        password_hash=hash_password(user_in.password),
        is_admin=first_account,
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(db_user)
    from app.services.keyword_service import seed_default_keywords

    seed_default_keywords(db, db_user.id)
    return db_user


def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email.strip().lower())
    if not user or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
