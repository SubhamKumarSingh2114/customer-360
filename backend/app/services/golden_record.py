from collections import defaultdict
from typing import Any
from sqlalchemy.orm import Session
from app.models import (
    BankingProduct,
    Customer,
    MatchCandidate,
    SourceIdMapping,
    SourceRecord,
    Transaction,
)
from app.matching.engine import evaluate_pair
from app.matching.union_find import UnionFind

# Trusted source priority: Core Banking > Loan System > Credit Card
SOURCE_PRIORITY = {
    "Core Banking": 1,
    "Loan System": 2,
    "Credit Card": 3,
}


def _select_survivor(
    records: list[SourceRecord],
    attr: str,
) -> tuple[Any, str | None, dict[str, Any]]:
    """Apply survivorship rules: valid/non-empty -> trusted source -> most recent."""
    candidates: list[tuple[int, str, Any, str]] = []
    conflicts: dict[str, Any] = {}

    for rec in records:
        val = getattr(rec, attr)
        if val is not None and str(val).strip() != "":
            priority = SOURCE_PRIORITY.get(rec.source_system, 99)
            reg_date = rec.registration_date or ""
            candidates.append((priority, reg_date, val, rec.source_system))
            conflicts[f"{rec.source_system}:{rec.source_customer_id}"] = val

    if not candidates:
        return None, None, {}

    # Sort by source priority ascending, then registration_date descending
    candidates.sort(key=lambda x: (x[0], "" if not x[1] else x[1]), reverse=False)
    best_val = candidates[0][2]
    best_source = candidates[0][3]
    unique_vals = {str(c[2]) for c in candidates}
    return best_val, best_source, (conflicts if len(unique_vals) > 1 else {})


def run_matching_and_golden_records(db: Session, threshold: float = 85.0) -> dict[str, int]:
    """Run blocking + exact/fuzzy matching + Union-Find + Golden Record creation."""
    records = db.query(SourceRecord).all()
    if not records:
        return {"source_records": 0, "golden_records": 0, "confirmed_matches": 0, "possible_matches": 0}

    rec_dicts = [
        {
            "id": r.id,
            "source_system": r.source_system,
            "source_customer_id": r.source_customer_id,
            "std_full_name": r.std_full_name,
            "std_email": r.std_email,
            "std_phone": r.std_phone,
            "std_address": r.std_address,
        }
        for r in records
    ]
    by_id = {r.id: r for r in records}

    # Blocking by normalized email, normalized phone, and first-name+last-initial to avoid O(N^2)
    blocks: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rd in rec_dicts:
        if rd["std_email"]:
            blocks[f"e:{rd['std_email']}"].append(rd)
        if rd["std_phone"]:
            blocks[f"p:{rd['std_phone']}"].append(rd)
        if rd["std_full_name"]:
            parts = rd["std_full_name"].lower().split()
            if len(parts) >= 2:
                blocks[f"n:{parts[0]}:{parts[1][0]}"].append(rd)

    uf = UnionFind(r.id for r in records)
    seen_pairs: set[tuple[int, int]] = set()
    confirmed_count = 0
    possible_count = 0

    for group in blocks.values():
        if len(group) < 2:
            continue
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                pair_key = (min(a["id"], b["id"]), max(a["id"], b["id"]))
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)

                res = evaluate_pair(a, b, threshold=threshold)
                if res.classification == "Confirmed":
                    uf.union(a["id"], b["id"])
                    confirmed_count += 1
                elif res.classification == "Possible":
                    possible_count += 1
                    existing = (
                        db.query(MatchCandidate)
                        .filter(
                            MatchCandidate.record_a_id == pair_key[0],
                            MatchCandidate.record_b_id == pair_key[1],
                        )
                        .first()
                    )
                    if not existing:
                        db.add(
                            MatchCandidate(
                                record_a_id=pair_key[0],
                                record_b_id=pair_key[1],
                                exact_match_fields=res.exact_match_fields,
                                name_similarity=res.name_similarity,
                                address_similarity=res.address_similarity,
                                overall_score=res.overall_score,
                                classification=res.classification,
                                review_status="Pending",
                                matching_attributes=res.matching_attributes,
                                conflicting_attributes=res.conflicting_attributes,
                            )
                        )

    # Clear previous Golden Records & mappings before rebuilding
    db.query(SourceIdMapping).delete()
    db.query(BankingProduct).delete()
    db.query(Customer).delete()
    db.flush()

    clusters = uf.groups()
    # Sort deterministically by min source record id
    clusters.sort(key=lambda c: min(c))

    source_to_customer_id: dict[str, int] = {}

    for seq, cluster_ids in enumerate(clusters, start=1):
        cluster_recs = [by_id[rid] for rid in cluster_ids]
        gr_id = f"GR{seq:06d}"

        full_name, name_src, name_conf = _select_survivor(cluster_recs, "std_full_name")
        email, email_src, email_conf = _select_survivor(cluster_recs, "std_email")
        phone, phone_src, phone_conf = _select_survivor(cluster_recs, "std_phone")
        address, addr_src, addr_conf = _select_survivor(cluster_recs, "std_address")
        dob, dob_src, dob_conf = _select_survivor(cluster_recs, "std_dob")

        conflicting = {}
        for field, conf in [
            ("full_name", name_conf),
            ("email", email_conf),
            ("phone", phone_conf),
            ("address", addr_conf),
            ("date_of_birth", dob_conf),
        ]:
            if conf:
                conflicting[field] = conf

        customer = Customer(
            golden_record_id=gr_id,
            full_name=full_name or "Unknown",
            email=email,
            phone=phone,
            address=address,
            date_of_birth=dob,
            status="Active",
            survivorship_metadata={
                "full_name": name_src,
                "email": email_src,
                "phone": phone_src,
                "address": addr_src,
                "date_of_birth": dob_src,
            },
            conflicting_values=conflicting or None,
        )
        db.add(customer)
        db.flush()

        for rec in cluster_recs:
            source_to_customer_id[rec.source_customer_id] = customer.id
            db.add(
                SourceIdMapping(
                    customer_id=customer.id,
                    source_record_id=rec.id,
                    source_system=rec.source_system,
                    source_customer_id=rec.source_customer_id,
                    match_confidence="Confirmed",
                )
            )
            payload = rec.raw_payload or {}
            if rec.source_system == "Core Banking":
                db.add(
                    BankingProduct(
                        customer_id=customer.id,
                        source_system=rec.source_system,
                        source_customer_id=rec.source_customer_id,
                        product_type="Account",
                        product_name=payload.get("account_type", "Savings"),
                        product_identifier=rec.source_customer_id,
                        status="Active",
                        opened_date=rec.registration_date,
                    )
                )
            elif rec.source_system == "Credit Card":
                db.add(
                    BankingProduct(
                        customer_id=customer.id,
                        source_system=rec.source_system,
                        source_customer_id=rec.source_customer_id,
                        product_type="Credit Card",
                        product_name=payload.get("card_type", "Credit Card"),
                        product_identifier=payload.get("card_number"),
                        status=payload.get("card_status", "Active"),
                        opened_date=rec.registration_date,
                    )
                )
            elif rec.source_system == "Loan System":
                db.add(
                    BankingProduct(
                        customer_id=customer.id,
                        source_system=rec.source_system,
                        source_customer_id=rec.source_customer_id,
                        product_type="Loan",
                        product_name=payload.get("loan_type", "Loan"),
                        product_identifier=payload.get("loan_id"),
                        amount=float(payload["loan_amount"]) if payload.get("loan_amount") else None,
                        status=payload.get("loan_status", "Active"),
                        opened_date=rec.registration_date,
                    )
                )

    # Link transactions to their Golden Record
    txs = db.query(Transaction).all()
    for tx in txs:
        cid = source_to_customer_id.get(tx.source_customer_id)
        if cid:
            tx.customer_id = cid

    db.commit()
    return {
        "source_records": len(records),
        "golden_records": len(clusters),
        "confirmed_matches": confirmed_count,
        "possible_matches": possible_count,
    }
