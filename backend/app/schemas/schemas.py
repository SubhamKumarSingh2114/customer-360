from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class CustomerCreate(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    status: str = "Active"


class CustomerUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    status: Optional[str] = None
    reason: Optional[str] = "Manual correction via Customer 360"


class SourceMappingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source_system: str
    source_customer_id: str
    match_confidence: str
    created_at: datetime


class BankingProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source_system: str
    source_customer_id: str
    product_type: str
    product_name: Optional[str] = None
    product_identifier: Optional[str] = None
    amount: Optional[float] = None
    status: str
    opened_date: Optional[str] = None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transaction_id: str
    customer_id: Optional[int] = None
    source_customer_id: str
    transaction_date: str
    transaction_type: str
    amount: float
    merchant: Optional[str] = None
    status: str


class AuditHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: int
    field_changed: str
    previous_value: Optional[str] = None
    new_value: Optional[str] = None
    changed_by: str
    reason: Optional[str] = None
    created_at: datetime


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    golden_record_id: str
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    status: str
    survivorship_metadata: Optional[dict[str, Any]] = None
    conflicting_values: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class CustomerDetailOut(CustomerOut):
    source_mappings: list[SourceMappingOut] = []
    products: list[BankingProductOut] = []
    transactions: list[TransactionOut] = []
    audit_history: list[AuditHistoryOut] = []


class IngestionJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    file_format: str
    source_system: str
    status: str
    total_records: int
    successful_records: int
    failed_records: int
    duplicate_records: int
    error_summary: Optional[list[dict[str, Any]]] = None
    created_at: datetime


class MatchReviewRequest(BaseModel):
    match_candidate_id: int
    decision: str = Field(..., pattern="^(Approved|Rejected)$")
    notes: Optional[str] = None


class MatchingRunRequest(BaseModel):
    threshold: float = Field(85.0, ge=50.0, le=100.0)
