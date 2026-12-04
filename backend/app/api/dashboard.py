from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.database.session import get_db
from app.models import (
    BankingProduct,
    Customer,
    DataQualityIssue,
    MatchCandidate,
    SourceRecord,
    Transaction,
    User,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview")
def dashboard_overview(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    total_source_records = db.query(SourceRecord).count()
    golden_records = db.query(Customer).count()
    total_transactions = db.query(Transaction).count()
    duplicate_records = max(0, total_source_records - golden_records)
    pending_reviews = db.query(MatchCandidate).filter(MatchCandidate.review_status == "Pending").count()

    missing_email = db.query(SourceRecord).filter(SourceRecord.std_email.is_(None)).count()
    missing_phone = db.query(SourceRecord).filter(SourceRecord.std_phone.is_(None)).count()
    dq_score = round(((total_source_records - (missing_email + missing_phone) * 0.5) / total_source_records) * 100, 2) if total_source_records else 100.0
    dq_score = max(0.0, min(100.0, dq_score))

    return {
        "total_source_records": total_source_records,
        "golden_records": golden_records,
        "total_transactions": total_transactions,
        "duplicate_records": duplicate_records,
        "data_quality_score": dq_score,
        "pending_match_reviews": pending_reviews,
    }


@router.get("/analytics")
def dashboard_analytics(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    source_dist = (
        db.query(SourceRecord.source_system, func.count(SourceRecord.id))
        .group_by(SourceRecord.source_system)
        .all()
    )
    product_dist = (
        db.query(BankingProduct.product_type, func.count(BankingProduct.id))
        .group_by(BankingProduct.product_type)
        .all()
    )
    dq_issues = (
        db.query(DataQualityIssue.issue_type, func.count(DataQualityIssue.id))
        .group_by(DataQualityIssue.issue_type)
        .all()
    )

    tx_rows = db.query(Transaction.transaction_date, Transaction.amount).all()
    monthly: dict[str, dict[str, float | int]] = defaultdict(lambda: {"count": 0, "volume": 0.0})
    for dt, amt in tx_rows:
        month = dt[:7] if dt and len(dt) >= 7 else "Unknown"
        monthly[month]["count"] += 1
        monthly[month]["volume"] = round(float(monthly[month]["volume"]) + float(amt or 0.0), 2)

    monthly_trends = [
        {"month": k, "count": v["count"], "volume": v["volume"]}
        for k, v in sorted(monthly.items())
    ]

    return {
        "source_distribution": [{"name": s, "count": c} for s, c in source_dist],
        "product_distribution": [{"name": p, "count": c} for p, c in product_dist],
        "data_quality_issues": [{"name": t, "count": c} for t, c in dq_issues],
        "monthly_transactions": monthly_trends,
    }
