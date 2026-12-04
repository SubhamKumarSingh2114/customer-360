from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.database.session import get_db
from app.models import Customer, User
from app.schemas.schemas import CustomerDetailOut, CustomerOut

router = APIRouter(prefix="/golden-records", tags=["Golden Records"])


@router.get("")
def list_golden_records(
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Customer)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Customer.golden_record_id.ilike(term),
                Customer.full_name.ilike(term),
                Customer.email.ilike(term),
            )
        )
    total = query.count()
    items = (
        query.order_by(Customer.golden_record_id.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": [
            {
                **CustomerOut.model_validate(c).model_dump(),
                "source_count": len(c.source_mappings),
                "sources": [
                    {"source_system": m.source_system, "source_customer_id": m.source_customer_id}
                    for m in c.source_mappings
                ],
            }
            for c in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{gr_id}", response_model=CustomerDetailOut)
def get_golden_record(
    gr_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    customer = (
        db.query(Customer)
        .filter(or_(Customer.golden_record_id == gr_id, Customer.id == (int(gr_id) if gr_id.isdigit() else -1)))
        .first()
    )
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Golden Record not found")
    return customer
