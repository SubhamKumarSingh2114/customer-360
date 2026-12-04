from dataclasses import dataclass
from typing import Any
from rapidfuzz import fuzz


@dataclass
class MatchResult:
    record_a_id: int
    record_b_id: int
    exact_match_fields: list[str]
    name_similarity: float
    address_similarity: float
    overall_score: float
    classification: str  # Confirmed, Possible, Non-Match
    matching_attributes: list[str]
    conflicting_attributes: list[str]


def compute_similarity(val_a: str | None, val_b: str | None) -> float:
    if not val_a or not val_b:
        return 0.0
    return round(float(fuzz.token_sort_ratio(val_a.lower(), val_b.lower())), 2)


def evaluate_pair(
    rec_a: dict[str, Any],
    rec_b: dict[str, Any],
    threshold: float = 85.0,
) -> MatchResult:
    """Evaluate two standardized source records using exact + RapidFuzz matching."""
    exact_fields: list[str] = []
    matching_attrs: list[str] = []
    conflicting_attrs: list[str] = []

    email_a = rec_a.get("std_email")
    email_b = rec_b.get("std_email")
    phone_a = rec_a.get("std_phone")
    phone_b = rec_b.get("std_phone")
    name_a = rec_a.get("std_full_name")
    name_b = rec_b.get("std_full_name")
    addr_a = rec_a.get("std_address")
    addr_b = rec_b.get("std_address")

    if email_a and email_b:
        if email_a == email_b:
            exact_fields.append("email")
            matching_attrs.append("email")
        else:
            conflicting_attrs.append("email")

    if phone_a and phone_b:
        if phone_a == phone_b:
            exact_fields.append("phone")
            matching_attrs.append("phone")
        else:
            conflicting_attrs.append("phone")

    name_sim = compute_similarity(name_a, name_b)
    if name_sim >= threshold:
        matching_attrs.append("name")
    elif name_a and name_b and name_sim < 60.0:
        conflicting_attrs.append("name")

    addr_sim = compute_similarity(addr_a, addr_b)
    if addr_sim >= threshold:
        matching_attrs.append("address")
    elif addr_a and addr_b and addr_sim < 60.0:
        conflicting_attrs.append("address")

    # Conservative decision rules:
    # 1. Never auto-merge on shared phone number alone.
    # 2. Confirmed if exact email match OR (exact phone + name >= threshold) OR (name >= threshold and address >= threshold).
    # 3. Possible if exact phone alone (without name confirmation) OR name >= threshold with conflicting/missing other fields.
    if "email" in exact_fields:
        classification = "Confirmed"
        overall_score = max(95.0, name_sim)
    elif "phone" in exact_fields and name_sim >= threshold:
        classification = "Confirmed"
        overall_score = round((100.0 + name_sim) / 2.0, 2)
    elif name_sim >= threshold and addr_sim >= threshold:
        classification = "Confirmed"
        overall_score = round((name_sim + addr_sim) / 2.0, 2)
    elif "phone" in exact_fields or name_sim >= threshold:
        classification = "Possible"
        overall_score = round(max(name_sim, 75.0 if "phone" in exact_fields else name_sim), 2)
    else:
        classification = "Non-Match"
        overall_score = round(max(name_sim, addr_sim) * 0.5, 2)

    return MatchResult(
        record_a_id=rec_a["id"],
        record_b_id=rec_b["id"],
        exact_match_fields=exact_fields,
        name_similarity=name_sim,
        address_similarity=addr_sim,
        overall_score=overall_score,
        classification=classification,
        matching_attributes=matching_attrs,
        conflicting_attributes=conflicting_attrs,
    )
