from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from fastapi import Depends
from jose import jwt, JWTError

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services import user_service
from app.services.email_service import send_email
from app.schemas.user import (
    UserCreate, UserOut, PasswordChange, ForgotPassword, ResetPassword,
)
from app.utils.rate_limit import auth_limiter, register_limiter

router = APIRouter()


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"iat": now, "exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_reset_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": "reset",
        "iat": now,
        "exp": now + timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def register(user_in: UserCreate, request: Request, db: Session = Depends(get_db)):
    if not register_limiter.allow(_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de requetes. Reessayez plus tard.",
        )
    user = user_service.create_user(db, user_in)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email deja utilise",
        )
    return user


@router.post("/token")
def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    client_ip = _client_ip(request)
    if not auth_limiter.allow(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de requetes. Reessayez plus tard.",
        )
    user = user_service.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants invalides",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/forgot-password")
def forgot_password(payload: ForgotPassword, request: Request, db: Session = Depends(get_db)):
    if not auth_limiter.allow(_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de requetes. Reessayez plus tard.",
        )
    email = (payload.email or "").strip().lower()
    user = user_service.get_user_by_email(db, email)
    if user and user.is_active:
        token = create_reset_token(user.id)
        link = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={token}"
        send_email(
            user.email,
            "OuScrap - reinitialisation du mot de passe",
            f"Pour choisir un nouveau mot de passe, ouvrez ce lien (valable "
            f"{settings.RESET_TOKEN_EXPIRE_MINUTES} minutes) :\n{link}\n",
        )
    # Reponse identique que le compte existe ou non (pas d'enumeration d'e-mails).
    return {"ok": True, "message": "Si un compte existe pour cet e-mail, un lien de reinitialisation a ete envoye."}


@router.post("/reset-password")
def reset_password(payload: ResetPassword, request: Request, db: Session = Depends(get_db)):
    if not auth_limiter.allow(_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de requetes. Reessayez plus tard.",
        )
    try:
        data = jwt.decode(payload.token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if data.get("type") != "reset":
            raise ValueError("type de jeton invalide")
        user_id = int(data.get("sub"))
    except (JWTError, ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Lien de reinitialisation invalide ou expire")
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=400, detail="Lien de reinitialisation invalide ou expire")
    user.password_hash = user_service.hash_password(payload.new_password)
    db.commit()
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user = db.query(User).filter(User.id == current_user.get("id")).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouve")
    return user


@router.post("/change-password")
def change_password(payload: PasswordChange, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user = db.query(User).filter(User.id == current_user.get("id")).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouve")
    if not user_service.verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Mot de passe actuel incorrect")
    user.password_hash = user_service.hash_password(payload.new_password)
    db.commit()
    return {"ok": True}
