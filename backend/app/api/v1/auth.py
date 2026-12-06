from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import enforce_rate_limit
from app.core.security import create_access_token, hash_password, sanitize_text_input, verify_password
from app.models.orm import AdminAuditLog, Notification, User, UserProfile
from app.schemas.auth import (
    AuthTokenResponse,
    UserLoginRequest,
    UserProfileSchema,
    UserRegisterRequest,
    UserResponse,
)
from app.services.seed_service import DEFAULT_SAFETY_CHECKLIST

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _serialize_user(user: User) -> UserResponse:
    prof = user.profile
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        profile=UserProfileSchema(
            preferred_language=prof.preferred_language,
            theme_preference=prof.theme_preference,
            allow_external_lookup=prof.allow_external_lookup,
            store_scan_content=prof.store_scan_content,
            retention_days=prof.retention_days,
            safety_checklist=prof.safety_checklist or {},
            awareness_score=prof.awareness_score,
        ) if prof else None,
    )


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
async def register(request: Request, payload: UserRegisterRequest, db: Session = Depends(get_db)):
    await enforce_rate_limit(request, bucket="auth", limit=20)
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.")

    user = User(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        full_name=sanitize_text_input(payload.full_name, 160),
        role="user",
        is_active=True,
        is_verified=True,
        last_login_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.flush()

    profile = UserProfile(
        user_id=user.id,
        preferred_language=payload.preferred_language,
        theme_preference="dark",
        allow_external_lookup=False,
        store_scan_content=True,
        retention_days=30,
        safety_checklist=dict(DEFAULT_SAFETY_CHECKLIST),
        awareness_score=0,
    )
    db.add(profile)
    db.add(
        Notification(
            user_id=user.id,
            title="Account Created — Configure Your Privacy Controls",
            message="Your SCAMNEX workspace is active. You can manage external lookup consent and retention policies anytime in Settings.",
            notification_type="security",
            link_url="/settings",
        )
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email, user.role)
    return AuthTokenResponse(access_token=token, user=_serialize_user(user))


@router.post("/login", response_model=AuthTokenResponse)
async def login(request: Request, payload: UserLoginRequest, db: Session = Depends(get_db)):
    await enforce_rate_limit(request, bucket="auth", limit=30)
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This account has been deactivated.")

    user.last_login_at = datetime.now(timezone.utc)
    db.add(
        AdminAuditLog(
            actor_user_id=user.id,
            actor_role=user.role,
            action="user_login",
            target_type="user",
            target_id=user.id,
            details={"email": user.email},
            ip_address=request.client.host if request.client else None,
        )
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email, user.role)
    return AuthTokenResponse(access_token=token, user=_serialize_user(user))


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return _serialize_user(current_user)


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.add(
        AdminAuditLog(
            actor_user_id=current_user.id,
            actor_role=current_user.role,
            action="user_logout",
            target_type="user",
            target_id=current_user.id,
            details={},
        )
    )
    db.commit()
    return {"status": "logged_out"}
