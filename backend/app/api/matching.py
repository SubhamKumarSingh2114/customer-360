from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_roles
from app.database.session import get_db
from app.models import (
    CustomerAuditHistory,
    MatchCandidate,
    ReviewDecision,
    SourceIdMapping,
    User,
)
from app.schemas.schemas import MatchReviewRequest, MatchingRunRequest
from app.services.golden_record import run_matching_and_golden_records

router = APIRouter(prefix="/matching", tags=["Identity Matching"])


@router.post("/run")
def run_matching(
    payload: MatchingRunRequest = MatchingRunRequest(),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("Admin", "Data Analyst")),
):
    return run_matching_and_golden_records(db, threshold=payload.threshold)


@router.get("/candidates")
def list_candidates(
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(MatchCandidate)
    if status_filter:
        query = query.filter(MatchCandidate.review_status == status_filter)
    total = query.count()
    items = (
        query.order_by(desc(MatchCandidate.overall_score))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    results = []
    for mc in items:
        results.append({
            "id": mc.id,
            "record_a": {
                "id": mc.record_a.id,
                "source_system": mc.record_a.source_system,
                "source_customer_id": mc.record_a.source_customer_id,
                "full_name": mc.record_a.std_full_name,
                "email": mc.record_a.std_email,
                "phone": mc.record_a.std_phone,
                "address": mc.record_a.std_address,
            },
            "record_b": {
                "id": mc.record_b.id,
                "source_system": mc.record_b.source_system,
                "source_customer_id": mc.record_b.source_customer_id,
                "full_name": mc.record_b.std_full_name,
                "email": mc.record_b.std_email,
                "phone": mc.record_b.std_phone,
                "address": mc.record_b.std_address,
            },
            "exact_match_fields": mc.exact_match_fields or [],
            "name_similarity": mc.name_similarity,
            "address_similarity": mc.address_similarity,
            "overall_score": mc.overall_score,
            "classification": mc.classification,
            "review_status": mc.review_status,
            "matching_attributes": mc.matching_attributes or [],
            "conflicting_attributes": mc.conflicting_attributes or [],
        })
    return {"items": results, "total": total, "page": page, "page_size": page_size}


@router.post("/review")
def review_match(
    payload: MatchReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Reviewer")),
):
    mc = db.query(MatchCandidate).filter(MatchCandidate.id == payload.match_candidate_id).first()
    if not mc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match candidate not found")

    mc.review_status = payload.decision
    db.add(
        ReviewDecision(
            match_candidate_id=mc.id,
            reviewer_id=current_user.id,
            reviewer_email=current_user.email,
            decision=payload.decision,
            notes=payload.notes,
        )
    )

    if payload.decision == "Approved":
        map_a = db.query(SourceIdMapping).filter(SourceIdMapping.source_record_id == mc.record_a_id).first()
        map_b = db.query(SourceIdMapping).filter(SourceIdMapping.source_record_id == mc.record_b_id).first()
        if map_a and map_b and map_a.customer_id != map_b.customer_id:
            target_cust_id = min(map_a.customer_id, map_b.customer_id)
            source_cust_id = max(map_a.customer_id, map_b.customer_id)
            db.query(SourceIdMapping).filter(SourceIdMapping.customer_id == source_cust_id).update(
                {"customer_id": target_cust_id}
            )
            db.add(
                CustomerAuditHistory(
                    customer_id=target_cust_id,
                    field_changed="identity_merge",
                    previous_value=f"Customer#{source_cust_id}",
                    new_value=f"Merged into Customer#{target_cust_id}",
                    changed_by=current_user.email,
                    reason=payload.notes or "Approved manual match review",
                )
            )

    db.commit()
    return {"status": "ok", "match_candidate_id": mc.id, "decision": payload.decision}


@router.get("/statistics")
def matching_statistics(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    total = db.query(MatchCandidate).count()
    pending = db.query(MatchCandidate).filter(MatchCandidate.review_status == "Pending").count()
    approved = db.query(MatchCandidate).filter(MatchCandidate.review_status == "Approved").count()
    rejected = db.query(MatchCandidate).filter(MatchCandidate.review_status == "Rejected").count()
    return {
        "total_candidates": total,
        "pending_reviews": pending,
        "approved_reviews": approved,
        "rejected_reviews": rejected,
    }
