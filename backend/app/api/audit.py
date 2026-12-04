from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.database.session import get_db
from app.models import CustomerAuditHistory, User
from app.schemas.schemas import AuditHistoryOut

router = APIRouter(tags=["Audit History"])


@router.get("/audit-history")
def list_audit_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(CustomerAuditHistory)
    total = query.count()
    items = (
        query.order_by(desc(CustomerAuditHistory.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": [AuditHistoryOut.model_validate(a) for a in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/customers/{customer_id}/audit", response_model=list[AuditHistoryOut])
def get_customer_audit(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return (
        db.query(CustomerAuditHistory)
        .filter(CustomerAuditHistory.customer_id == customer_id)
        .order_by(desc(CustomerAuditHistory.created_at))
        .all()
    )
