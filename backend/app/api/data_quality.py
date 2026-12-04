from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.database.session import get_db
from app.models import DataQualityIssue, SourceRecord, User

router = APIRouter(prefix="/data-quality", tags=["Data Quality"])


@router.get("/summary")
def data_quality_summary(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    total_records = db.query(SourceRecord).count()
    valid_records = db.query(SourceRecord).filter(SourceRecord.is_valid.is_(True)).count()
    invalid_records = total_records - valid_records
    missing_email = db.query(SourceRecord).filter(SourceRecord.std_email.is_(None)).count()
    missing_phone = db.query(SourceRecord).filter(SourceRecord.std_phone.is_(None)).count()
    duplicate_ids = db.query(DataQualityIssue).filter(DataQualityIssue.issue_type == "duplicate_id").count()
    total_issues = db.query(DataQualityIssue).count()

    dq_score = round(((total_records - (missing_email + missing_phone) * 0.5) / total_records) * 100, 2) if total_records else 100.0
    dq_score = max(0.0, min(100.0, dq_score))

    by_type = (
        db.query(DataQualityIssue.issue_type, func.count(DataQualityIssue.id))
        .group_by(DataQualityIssue.issue_type)
        .all()
    )

    return {
        "total_records": total_records,
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "missing_email_count": missing_email,
        "missing_phone_count": missing_phone,
        "duplicate_source_ids": duplicate_ids,
        "total_issues": total_issues,
        "data_quality_percentage": dq_score,
        "issues_by_type": [{"type": t, "count": c} for t, c in by_type],
    }


@router.get("/issues")
def list_data_quality_issues(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(DataQualityIssue)
    total = query.count()
    items = (
        query.order_by(desc(DataQualityIssue.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": [
            {
                "id": i.id,
                "source_system": i.source_system,
                "source_customer_id": i.source_customer_id,
                "field_name": i.field_name,
                "issue_type": i.issue_type,
                "original_value": i.original_value,
                "description": i.description,
                "created_at": i.created_at,
            }
            for i in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
