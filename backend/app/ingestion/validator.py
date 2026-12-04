from typing import Any


REQUIRED_COLUMNS_BY_SYSTEM: dict[str, set[str]] = {
    "Core Banking": {"customer_id", "full_name", "email", "phone_number", "address", "date_of_birth", "account_type", "registration_date"},
    "Credit Card": {"customer_id", "full_name", "email", "phone_number", "card_number", "card_type", "card_status", "registration_date"},
    "Loan System": {"customer_id", "full_name", "email", "phone_number", "address", "loan_id", "loan_type", "loan_amount", "loan_status"},
    "Transactions": {"transaction_id", "customer_source_id", "transaction_date", "transaction_type", "amount", "merchant", "transaction_status"},
}

MANDATORY_FIELDS_BY_SYSTEM: dict[str, tuple[str, ...]] = {
    "Core Banking": ("customer_id", "full_name"),
    "Credit Card": ("customer_id", "full_name"),
    "Loan System": ("customer_id", "full_name", "loan_id"),
    "Transactions": ("transaction_id", "customer_source_id", "amount"),
}


def validate_schema(source_system: str, records: list[dict[str, Any]]) -> None:
    if source_system not in REQUIRED_COLUMNS_BY_SYSTEM:
        raise ValueError(f"Unknown source system '{source_system}'.")
    if not records:
        raise ValueError("No records found in uploaded file.")
    required = REQUIRED_COLUMNS_BY_SYSTEM[source_system]
    present = set(records[0].keys())
    missing = required - present
    if missing:
        raise ValueError(f"Missing required columns for {source_system}: {sorted(missing)}")


def validate_record(source_system: str, record: dict[str, Any]) -> list[dict[str, str]]:
    """Return a list of data quality issues for a single record."""
    issues: list[dict[str, str]] = []
    mandatory = MANDATORY_FIELDS_BY_SYSTEM.get(source_system, ("customer_id", "full_name"))
    for field in mandatory:
        val = record.get(field)
        if val is None or str(val).strip() == "":
            issues.append({
                "field_name": field,
                "issue_type": "missing_value",
                "original_value": "" if val is None else str(val),
                "description": f"Mandatory field '{field}' is missing or empty.",
            })
    return issues
