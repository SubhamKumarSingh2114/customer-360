from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.database.session import get_db
from app.models import Transaction, User
from app.schemas.schemas import TransactionOut

router = APIRouter(tags=["Transactions"])


@router.get("/transactions")
def list_transactions(
    search: Optional[str] = None,
    transaction_type: Optional[str] = None,
    status_filter: Optional[str] = Query(None, alias="status"),
    sort_by: str = Query("transaction_date"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Transaction)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Transaction.transaction_id.ilike(term),
                Transaction.source_customer_id.ilike(term),
                Transaction.merchant.ilike(term),
            )
        )
    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)
    if status_filter:
        query = query.filter(Transaction.status == status_filter)

    total = query.count()
    sort_col = getattr(Transaction, sort_by, Transaction.transaction_date)
    order_fn = asc if sort_order == "asc" else desc
    items = (
        query.order_by(order_fn(sort_col))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": [TransactionOut.model_validate(t) for t in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/customers/{customer_id}/transactions", response_model=list[TransactionOut])
def get_customer_transactions(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return (
        db.query(Transaction)
        .filter(Transaction.customer_id == customer_id)
        .order_by(desc(Transaction.transaction_date))
        .all()
    )
