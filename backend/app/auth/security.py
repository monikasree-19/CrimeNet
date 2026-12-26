import os
from datetime import datetime, timedelta, timezone
from typing import Optional, List
import jwt
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from app.database.connection import get_db
from app.models.user import User, UserRole

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET", "c2VjcmV0LWludGVsbGlnZW5jZS1rZXktZm9yLWF1dGhlbnRpY2F0aW9uLTIwMjY=")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 480))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        if bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8')):
            return True
    except Exception:
        pass
    return False


def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    now_utc = datetime.now(timezone.utc)
    if expires_delta:
        expire = now_utc + expires_delta
    else:
        expire = now_utc + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: Optional[str] = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Optional[User]:
    if not token:
        # Fallback to demo investigator user for anonymous demo requests
        demo_user = db.query(User).filter(User.username == "investigator").first()
        if demo_user:
            return demo_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token subject")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

    user = db.query(User).filter(User.username == username).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user


def require_role(allowed_roles: List[UserRole]):
    def role_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        role_enum = current_user.role
        if isinstance(role_enum, str):
            try:
                role_enum = UserRole(role_enum)
            except ValueError:
                pass

        if role_enum not in allowed_roles and role_enum != UserRole.ADMIN:
            # Audit the denied access attempt
            try:
                from app.models.intelligence import AuditLog
                role_str = role_enum.value if hasattr(role_enum, 'value') else str(role_enum)
                allowed_str = [r.value if hasattr(r, 'value') else str(r) for r in allowed_roles]
                denied_log = AuditLog(
                    username=current_user.username,
                    role=role_str,
                    action="Access Denied",
                    resource="RBAC:AuthorizationGate",
                    status="DENIED",
                    details=f"Role '{role_str}' denied access. Endpoint requires one of: {allowed_str}"
                )
                db.add(denied_log)
                db.commit()
            except Exception:
                db.rollback()

            allowed_str = [r.value if hasattr(r, 'value') else str(r) for r in allowed_roles]
            role_str = role_enum.value if hasattr(role_enum, 'value') else str(role_enum)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation not permitted for role '{role_str}'. Requires one of: {allowed_str}"
            )
        return current_user
    return role_checker
