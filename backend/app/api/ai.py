from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.database.connection import get_db
from app.ai.graph_rag import get_rag_assistant
from app.schemas.schemas import AIQueryRequest, AIQueryResponse
from app.models.intelligence import AuditLog
from app.models.user import User, UserRole
from app.auth.security import require_role

router = APIRouter(prefix="/ai", tags=["AI Investigation Assistant"])


@router.post("/query", response_model=AIQueryResponse)
def query_ai_assistant(
    payload: AIQueryRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR, UserRole.ANALYST])),
    db: Session = Depends(get_db)
):
    assistant = get_rag_assistant()
    result = assistant.generate_grounded_response(
        db=db,
        question=payload.question,
        entity_id=payload.entity_id,
        case_id=payload.case_id
    )

    # Log to audit
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="AI Query",
        resource=f"Entity:{payload.entity_id or 'General'}",
        status="SUCCESS",
        details=f"Prompt: {payload.question[:100]}"
    )
    db.add(audit)
    db.commit()

    return AIQueryResponse(
        answer=result["answer"],
        grounded_entities=result["grounded_entities"],
        evidence_citations=result["evidence_citations"]
    )
