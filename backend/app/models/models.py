from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Customer(Base):
    """Unified Golden Record customer entity."""

    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    golden_record_id = Column(String(20), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(50), nullable=True, index=True)
    address = Column(Text, nullable=True)
    date_of_birth = Column(String(20), nullable=True)
    status = Column(String(50), default="Active", nullable=False, index=True)
    survivorship_metadata = Column(JSON, nullable=True)
    conflicting_values = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    source_mappings = relationship("SourceIdMapping", back_populates="customer", cascade="all, delete-orphan")
    products = relationship("BankingProduct", back_populates="customer", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="customer", cascade="all, delete-orphan")
    audit_history = relationship("CustomerAuditHistory", back_populates="customer", cascade="all, delete-orphan")


class SourceRecord(Base):
    """Raw and standardized customer records ingested from banking source systems."""

    __tablename__ = "source_records"

    id = Column(Integer, primary_key=True, index=True)
    source_system = Column(String(50), nullable=False, index=True)
    source_customer_id = Column(String(100), nullable=False, index=True)
    ingestion_job_id = Column(Integer, ForeignKey("ingestion_jobs.id", ondelete="SET NULL"), nullable=True)

    # Original values preserved for traceability
    raw_full_name = Column(String(255), nullable=True)
    raw_email = Column(String(255), nullable=True)
    raw_phone = Column(String(100), nullable=True)
    raw_address = Column(Text, nullable=True)
    raw_dob = Column(String(50), nullable=True)
    raw_payload = Column(JSON, nullable=True)

    # Standardized values
    std_full_name = Column(String(255), nullable=True, index=True)
    std_email = Column(String(255), nullable=True, index=True)
    std_phone = Column(String(50), nullable=True, index=True)
    std_address = Column(Text, nullable=True)
    std_dob = Column(String(20), nullable=True)

    registration_date = Column(String(50), nullable=True)
    is_valid = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("source_system", "source_customer_id", name="uq_source_system_customer_id"),
        Index("ix_source_records_email_phone", "std_email", "std_phone"),
    )

    ingestion_job = relationship("IngestionJob", back_populates="source_records")
    mapping = relationship("SourceIdMapping", back_populates="source_record", uselist=False)


class SourceIdMapping(Base):
    """Links original source-system customer IDs to unified Golden Record IDs."""

    __tablename__ = "source_id_mappings"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    source_record_id = Column(Integer, ForeignKey("source_records.id", ondelete="CASCADE"), nullable=False, unique=True)
    source_system = Column(String(50), nullable=False, index=True)
    source_customer_id = Column(String(100), nullable=False, index=True)
    match_confidence = Column(String(50), default="Confirmed", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("source_system", "source_customer_id", name="uq_mapping_source_id"),
    )

    customer = relationship("Customer", back_populates="source_mappings")
    source_record = relationship("SourceRecord", back_populates="mapping")


class BankingProduct(Base):
    """Banking products (accounts, credit cards, loans) linked to a Golden Record."""

    __tablename__ = "banking_products"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    source_system = Column(String(50), nullable=False, index=True)
    source_customer_id = Column(String(100), nullable=False)
    product_type = Column(String(100), nullable=False)  # Account, Credit Card, Loan
    product_name = Column(String(100), nullable=True)   # Savings, Platinum, Home Loan, etc.
    product_identifier = Column(String(100), nullable=True)  # Masked card number or Loan ID
    amount = Column(Float, nullable=True)
    status = Column(String(50), default="Active", nullable=False)
    opened_date = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    customer = relationship("Customer", back_populates="products")


class Transaction(Base):
    """Financial transactions linked to Golden Records."""

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(100), unique=True, nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=True, index=True)
    source_customer_id = Column(String(100), nullable=False, index=True)
    transaction_date = Column(String(50), nullable=False, index=True)
    transaction_type = Column(String(50), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    merchant = Column(String(255), nullable=True)
    status = Column(String(50), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    customer = relationship("Customer", back_populates="transactions")


class IngestionJob(Base):
    """Tracks file ingestion runs and summary statistics."""

    __tablename__ = "ingestion_jobs"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_format = Column(String(20), nullable=False)  # CSV, JSONL
    source_system = Column(String(50), nullable=False, index=True)
    status = Column(String(50), default="Completed", nullable=False)
    total_records = Column(Integer, default=0, nullable=False)
    successful_records = Column(Integer, default=0, nullable=False)
    failed_records = Column(Integer, default=0, nullable=False)
    duplicate_records = Column(Integer, default=0, nullable=False)
    error_summary = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    source_records = relationship("SourceRecord", back_populates="ingestion_job")


class DataQualityIssue(Base):
    """Records validation and data-quality issues discovered during ingestion."""

    __tablename__ = "data_quality_issues"

    id = Column(Integer, primary_key=True, index=True)
    ingestion_job_id = Column(Integer, ForeignKey("ingestion_jobs.id", ondelete="CASCADE"), nullable=True)
    source_system = Column(String(50), nullable=False, index=True)
    source_customer_id = Column(String(100), nullable=True)
    field_name = Column(String(100), nullable=False)
    issue_type = Column(String(100), nullable=False, index=True)  # missing_value, invalid_format, duplicate_id
    original_value = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class MatchCandidate(Base):
    """Stores candidate pairs for identity matching and manual review."""

    __tablename__ = "match_candidates"

    id = Column(Integer, primary_key=True, index=True)
    record_a_id = Column(Integer, ForeignKey("source_records.id", ondelete="CASCADE"), nullable=False)
    record_b_id = Column(Integer, ForeignKey("source_records.id", ondelete="CASCADE"), nullable=False)
    exact_match_fields = Column(JSON, nullable=True)
    name_similarity = Column(Float, default=0.0, nullable=False)
    address_similarity = Column(Float, default=0.0, nullable=False)
    overall_score = Column(Float, default=0.0, nullable=False)
    classification = Column(String(50), nullable=False, index=True)  # Confirmed, Possible, Non-Match
    review_status = Column(String(50), default="Pending", nullable=False, index=True)  # Pending, Approved, Rejected, Auto-Merged
    matching_attributes = Column(JSON, nullable=True)
    conflicting_attributes = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("record_a_id", "record_b_id", name="uq_match_candidate_pair"),
    )

    record_a = relationship("SourceRecord", foreign_keys=[record_a_id])
    record_b = relationship("SourceRecord", foreign_keys=[record_b_id])
    decisions = relationship("ReviewDecision", back_populates="match_candidate", cascade="all, delete-orphan")


class CustomerAuditHistory(Base):
    """Audit trail for manual corrections and Golden Record updates."""

    __tablename__ = "customer_audit_history"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    field_changed = Column(String(100), nullable=False)
    previous_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    changed_by = Column(String(255), nullable=False)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    customer = relationship("Customer", back_populates="audit_history")


class User(Base):
    """Application users for authentication and RBAC."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="Read-only User", nullable=False)  # Admin, Data Analyst, Reviewer, Read-only User
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class ReviewDecision(Base):
    """Tracks manual reviewer decisions on uncertain match candidates."""

    __tablename__ = "review_decisions"

    id = Column(Integer, primary_key=True, index=True)
    match_candidate_id = Column(Integer, ForeignKey("match_candidates.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewer_email = Column(String(255), nullable=False)
    decision = Column(String(50), nullable=False)  # Approved, Rejected
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    match_candidate = relationship("MatchCandidate", back_populates="decisions")
