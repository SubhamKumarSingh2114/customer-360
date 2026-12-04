from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, func, or_
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_roles
from app.database.session import get_db
from app.models import Customer, CustomerAuditHistory, SourceIdMapping, User
from app.schemas.schemas import CustomerCreate, CustomerDetailOut, CustomerOut, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/search")
def search_customers(
    q: str = Query(..., min_length=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    term = f"%{q.strip()}%"
    items = (
        db.query(Customer)
        .filter(
            or_(
                Customer.full_name.ilike(term),
                Customer.email.ilike(term),
                Customer.phone.ilike(term),
                Customer.golden_record_id.ilike(term),
            )
        )
        .limit(limit)
        .all()
    )
    return [CustomerOut.model_validate(c) for c in items]


@router.get("")
def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    source_system: Optional[str] = None,
    status_filter: Optional[str] = Query(None, alias="status"),
    sort_by: str = Query("golden_record_id"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Customer)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Customer.full_name.ilike(term),
                Customer.email.ilike(term),
                Customer.phone.ilike(term),
                Customer.golden_record_id.ilike(term),
            )
        )
    if source_system:
        query = query.join(SourceIdMapping).filter(SourceIdMapping.source_system == source_system).distinct()
    if status_filter:
        query = query.filter(Customer.status == status_filter)

    total = query.count()
    sort_col = getattr(Customer, sort_by, Customer.golden_record_id)
    order_fn = asc if sort_order == "asc" else desc
    customers = (
        query.order_by(order_fn(sort_col))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    results = []
    for c in customers:
        sources = sorted({m.source_system for m in c.source_mappings})
        results.append({
            "id": c.id,
            "golden_record_id": c.golden_record_id,
            "full_name": c.full_name,
            "email": c.email,
            "phone": c.phone,
            "status": c.status,
            "source_systems": sources,
            "product_count": len(c.products),
            "created_at": c.created_at,
        })

    return {"items": results, "total": total, "page": page, "page_size": page_size}


@router.get("/{customer_id}", response_model=CustomerDetailOut)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return customer


@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("Admin", "Data Analyst")),
):
    max_id = db.query(func.max(Customer.id)).scalar() or 0
    gr_id = f"GR{max_id + 1:06d}"
    customer = Customer(
        golden_record_id=gr_id,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        address=payload.address,
        date_of_birth=payload.date_of_birth,
        status=payload.status,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.put("/{customer_id}", response_model=CustomerOut)
def update_customer(
    customer_id: int,
    payload: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Reviewer")),
):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

    updatable_fields = ("full_name", "email", "phone", "address", "date_of_birth", "status")
    for field in updatable_fields:
        new_val = getattr(payload, field)
        if new_val is not None:
            old_val = getattr(customer, field)
            if str(old_val or "") != str(new_val):
                db.add(
                    CustomerAuditHistory(
                        customer_id=customer.id,
                        field_changed=field,
                        previous_value=str(old_val) if old_val is not None else None,
                        new_value=str(new_val),
                        changed_by=current_user.email,
                        reason=payload.reason,
                    )
                )
                setattr(customer, field, new_val)

    db.commit()
    db.refresh(customer)
    return customer


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("Admin")),
):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    db.delete(customer)
    db.commit()
