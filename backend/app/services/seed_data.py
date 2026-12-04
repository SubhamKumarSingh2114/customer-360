from pathlib import Path
from app.database.session import Base, SessionLocal, engine
from app.main import _seed_default_users
from app.services.dataset_generator import generate_datasets
from app.services.golden_record import run_matching_and_golden_records
from app.services.ingestion_service import ingest_file


def seed_all() -> dict:
    Base.metadata.create_all(bind=engine)
    _seed_default_users()

    data_dir = Path(__file__).resolve().parents[3] / "data" / "generated"
    gen_summary = generate_datasets(data_dir, seed=42)

    db = SessionLocal()
    try:
        ingest_file(db, "core_banking.csv", (data_dir / "core_banking.csv").read_bytes(), "Core Banking")
        ingest_file(db, "credit_card.csv", (data_dir / "credit_card.csv").read_bytes(), "Credit Card")
        ingest_file(db, "loan_system.jsonl", (data_dir / "loan_system.jsonl").read_bytes(), "Loan System")
        ingest_file(db, "transactions.csv", (data_dir / "transactions.csv").read_bytes(), "Transactions")
        match_summary = run_matching_and_golden_records(db, threshold=85.0)
    finally:
        db.close()

    return {"generated": gen_summary, "matching": match_summary}


if __name__ == "__main__":
    import json
    result = seed_all()
    print(json.dumps(result, indent=2))
