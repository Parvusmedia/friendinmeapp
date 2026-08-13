from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models.enums import UserRole
from app.models.shelter import Shelter
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    RegisterShelterUserRequest,
    ResetPasswordRequest,
    ResetPasswordResponse,
    TokenResponse,
)
from app.services.email_service import EmailService
from app.utils.dependencies import require_admin
from app.utils.rate_limit import check_rate_limit
from app.utils.security import (
    create_access_token,
    create_password_reset_token,
    decode_password_reset_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

_GENERIC_FORGOT_MSG = (
    "Si el email está registrado, recibirás un enlace para restablecer la contraseña."
)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    settings = get_settings()
    check_rate_limit(
        request,
        key="login",
        limit=settings.rate_limit_login_per_minute,
        window_seconds=60,
    )
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales incorrectas")
    token = create_access_token(
        {"sub": str(user.id), "role": user.role.value, "shelter_id": user.shelter_id}
    )
    return TokenResponse(access_token=token)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> ForgotPasswordResponse:
    settings = get_settings()
    check_rate_limit(
        request,
        key="password_reset",
        limit=settings.rate_limit_password_reset_per_hour,
        window_seconds=3600,
    )
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if user:
        token = create_password_reset_token(user.id)
        reset_url = (
            f"{settings.public_base_url.rstrip('/')}/panel/reset-password"
            f"?token={token}"
        )
        EmailService().send_password_reset_link(
            to_email=user.email,
            reset_url=reset_url,
            expires_minutes=settings.password_reset_expire_minutes,
        )
    return ForgotPasswordResponse(message=_GENERIC_FORGOT_MSG)


@router.post("/reset-password", response_model=ResetPasswordResponse)
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> ResetPasswordResponse:
    settings = get_settings()
    check_rate_limit(
        request,
        key="password_reset_confirm",
        limit=settings.rate_limit_password_reset_per_hour,
        window_seconds=3600,
    )
    user_id = decode_password_reset_token(payload.token.strip())
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Enlace inválido o caducado. Solicita uno nuevo.",
        )
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Enlace inválido o caducado. Solicita uno nuevo.",
        )
    user.password_hash = hash_password(payload.password)
    db.commit()
    return ResetPasswordResponse(message="Contraseña actualizada. Ya puedes iniciar sesión.")


@router.post("/register-shelter-user", response_model=TokenResponse)
def register_shelter_user(
    payload: RegisterShelterUserRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> TokenResponse:
    shelter = db.get(Shelter, payload.shelter_id)
    if not shelter:
        raise HTTPException(status_code=404, detail="Refugio no encontrado")
    exists = db.query(User).filter(User.email == payload.email.lower()).first()
    if exists:
        raise HTTPException(status_code=400, detail="Email ya registrado")
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        role=UserRole.shelter,
        shelter_id=payload.shelter_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(
        {"sub": str(user.id), "role": user.role.value, "shelter_id": user.shelter_id}
    )
    return TokenResponse(access_token=token)
