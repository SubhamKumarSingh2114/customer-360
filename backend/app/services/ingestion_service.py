from typing import Any
from sqlalchemy.orm import Session
from app.ingestion.cleaner import clean_address, clean_email, clean_name, clean_phone
from app.ingestion.readers import read_records
from app.ingestion.validator import validate_record, validate_schema
from app.models import DataQualityIssue, IngestionJob, SourceRecord, Transaction


def ingest_file(
    db: Session,
    filename: str,
    content: bytes,
    source_system: str,
) -> IngestionJob:
    """Ingest a CSV or JSONL file into source_records or transactions."""
    file_format, records = read_records(filename, content)
    validate_schema(source_system, records)

    job = IngestionJob(
        filename=filename,
        file_format=file_format,
        source_system=source_system,
        status="Processing",
        total_records=len(records),
    )
    db.add(job)
    db.flush()

    success = 0
    failed = 0
    duplicates = 0
    errors: list[dict[str, Any]] = []

    if source_system == "Transactions":
        seen_tx: set[str] = set()
        for row in records:
            issues = validate_record(source_system, row)
            tx_id = str(row.get("transaction_id", "")).strip()
            if issues:
                failed += 1
                for iss in issues:
                    db.add(DataQualityIssue(ingestion_job_id=job.id, source_system=source_system, source_customer_id=row.get("customer_source_id"), **iss))
                continue
            if tx_id in seen_tx or db.query(Transaction).filter(Transaction.transaction_id == tx_id).first():
                duplicates += 1
                db.add(
                    DataQualityIssue(
                        ingestion_job_id=job.id,
                        source_system=source_system,
                        source_customer_id=row.get("customer_source_id"),
                        field_name="transaction_id",
                        issue_type="duplicate_id",
                        original_value=tx_id,
                        description=f"Duplicate transaction_id '{tx_id}'.",
                    )
                )
                continue
            seen_tx.add(tx_id)
            db.add(
                Transaction(
                    transaction_id=tx_id,
                    source_customer_id=str(row["customer_source_id"]).strip(),
                    transaction_date=str(row["transaction_date"]).strip(),
                    transaction_type=str(row["transaction_type"]).strip(),
                    amount=float(row["amount"]),
                    merchant=str(row.get("merchant", "")).strip() or None,
                    status=str(row.get("transaction_status", "Completed")).strip(),
                )
            )
            success += 1
    else:
        seen_ids: set[str] = set()
        for row in records:
            cid = str(row.get("customer_id", "")).strip()
            issues = validate_record(source_system, row)
            if issues:
                failed += 1
                for iss in issues:
                    db.add(DataQualityIssue(ingestion_job_id=job.id, source_system=source_system, source_customer_id=cid or None, **iss))
                if len(errors) < 50:
                    errors.append({"source_customer_id": cid, "issues": issues})
                continue

            if cid in seen_ids or db.query(SourceRecord).filter(
                SourceRecord.source_system == source_system,
                SourceRecord.source_customer_id == cid,
            ).first():
                duplicates += 1
                db.add(
                    DataQualityIssue(
                        ingestion_job_id=job.id,
                        source_system=source_system,
                        source_customer_id=cid,
                        field_name="customer_id",
                        issue_type="duplicate_id",
                        original_value=cid,
                        description=f"Duplicate source customer_id '{cid}' in {source_system}.",
                    )
                )
                continue
            seen_ids.add(cid)

            std_name = clean_name(row.get("full_name"))
            std_email, email_valid = clean_email(row.get("email"))
            std_phone, phone_valid = clean_phone(row.get("phone_number"))
            std_addr = clean_address(row.get("address"))

            if row.get("email") and not email_valid:
                db.add(
                    DataQualityIssue(
                        ingestion_job_id=job.id,
                        source_system=source_system,
                        source_customer_id=cid,
                        field_name="email",
                        issue_type="invalid_format",
                        original_value=str(row.get("email")),
                        description="Email failed format validation.",
                    )
                )
            elif not row.get("email"):
                db.add(
                    DataQualityIssue(
                        ingestion_job_id=job.id,
                        source_system=source_system,
                        source_customer_id=cid,
                        field_name="email",
                        issue_type="missing_value",
                        original_value="",
                        description="Email is missing.",
                    )
                )

            if row.get("phone_number") and not phone_valid:
                db.add(
                    DataQualityIssue(
                        ingestion_job_id=job.id,
                        source_system=source_system,
                        source_customer_id=cid,
                        field_name="phone_number",
                        issue_type="invalid_format",
                        original_value=str(row.get("phone_number")),
                        description="Phone number failed 10-digit validation.",
                    )
                )
            elif not row.get("phone_number"):
                db.add(
                    DataQualityIssue(
                        ingestion_job_id=job.id,
                        source_system=source_system,
                        source_customer_id=cid,
                        field_name="phone_number",
                        issue_type="missing_value",
                        original_value="",
                        description="Phone number is missing.",
                    )
                )

            db.add(
                SourceRecord(
                    source_system=source_system,
                    source_customer_id=cid,
                    ingestion_job_id=job.id,
                    raw_full_name=row.get("full_name"),
                    raw_email=row.get("email"),
                    raw_phone=row.get("phone_number"),
                    raw_address=row.get("address"),
                    raw_dob=row.get("date_of_birth"),
                    raw_payload=row,
                    std_full_name=std_name,
                    std_email=std_email if email_valid else None,
                    std_phone=std_phone if phone_valid else None,
                    std_address=std_addr,
                    std_dob=row.get("date_of_birth"),
                    registration_date=row.get("registration_date"),
                    is_valid=True,
                )
            )
            success += 1

    job.successful_records = success
    job.failed_records = failed
    job.duplicate_records = duplicates
    job.error_summary = errors or None
    job.status = "Completed"
    db.commit()
    db.refresh(job)
    return job
