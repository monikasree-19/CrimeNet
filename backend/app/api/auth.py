from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.database.connection import get_db
from app.models.user import User
from app.models.intelligence import AuditLog
from app.schemas.schemas import LoginRequest, Token, UserResponse
from app.auth.security import verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

DEMO_PASSWORDS = {
    "investigator": ["demo123", "investigator2026", "investigator123"],
    "admin": ["admin2026", "admin123"],
    "analyst": ["analyst2026", "analyst123"],
    "viewer": ["viewer2026", "viewer123"],
}


@router.post("/login", response_model=Token)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    uname = credentials.username.strip().lower()
    user = db.query(User).filter(User.username.ilike(uname)).first()

    valid_demo = uname in DEMO_PASSWORDS and credentials.password in DEMO_PASSWORDS[uname]
    password_ok = False

    if user:
        if valid_demo or verify_password(credentials.password, user.hashed_password):
            password_ok = True

    if not user or not password_ok:
        # Audit failed login attempt
        try:
            failed_log = AuditLog(
                username=credentials.username,
                role="UNKNOWN",
                action="Login",
                resource="AUTH:Session",
                status="FAILED",
                details="Invalid credentials submitted"
            )
            db.add(failed_log)
            db.commit()
        except Exception:
            db.rollback()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Use investigator/demo123, admin/admin2026, analyst/analyst2026, or viewer/viewer2026"
        )

    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account inactive")

    now_utc = datetime.now(timezone.utc)
    user.last_login = now_utc

    role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)

    # Log successful login
    audit = AuditLog(
        username=user.username,
        role=role_str,
        action="Login",
        resource="AUTH:Session",
        status="SUCCESS",
        details=f"User {user.username} authenticated with role {role_str} via JWT"
    )
    db.add(audit)
    db.commit()

    token = create_access_token(data={"sub": user.username, "role": role_str})
    return Token(
        access_token=token,
        token_type="bearer",
        username=user.username,
        role=role_str,
        full_name=user.full_name
    )


@router.post("/logout", response_model=Dict[str, Any])
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Logout",
        resource="AUTH:Session",
        status="SUCCESS",
        details=f"User {current_user.username} logged out session"
    )
    db.add(audit)
    db.commit()

    return {
        "message": "Logged out successfully",
        "username": current_user.username,
        "role": role_str
    }


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return current_user
