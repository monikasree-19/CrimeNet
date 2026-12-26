from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from app.database.connection import get_db
from app.models.intelligence import AuditLog
from app.schemas.schemas import AuditLogSchema

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=List[Dict[str, Any]])
@router.get("/", response_model=List[Dict[str, Any]])
def list_audit_logs(
    action: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    limit: int = Query(50, ge=10, le=200),
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    if role:
        query = query.filter(AuditLog.role == role.upper())

    logs = query.order_by(AuditLog.timestamp.desc()).limit(limit).all()
    results = []
    for log in logs:
        results.append({
            "id": log.id,
            "timestamp": log.timestamp.strftime("%d %b %Y %H:%M:%S"),
            "username": log.username,
            "role": log.role,
            "action": log.action,
            "resource": log.resource,
            "status": log.status,
            "ip_address": log.ip_address,
            "details": log.details
        })
    return results
