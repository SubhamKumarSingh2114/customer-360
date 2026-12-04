from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import (
    audit,
    auth,
    customers,
    dashboard,
    data_quality,
    golden_records,
    ingestion,
    matching,
    transactions,
)
from app.core.config import get_settings
from app.core.security import get_password_hash
from app.database.session import Base, SessionLocal, engine
from app.models import User

settings = get_settings()


def _seed_default_users() -> None:
    db = SessionLocal()
    try:
        default_users = [
            ("admin@customer360.bank", "System Admin", "Admin@123", "Admin"),
            ("analyst@customer360.bank", "Data Analyst", "Analyst@123", "Data Analyst"),
            ("reviewer@customer360.bank", "Match Reviewer", "Reviewer@123", "Reviewer"),
            ("viewer@customer360.bank", "Read Only User", "Viewer@123", "Read-only User"),
        ]
        for email, full_name, password, role in default_users:
            if not db.query(User).filter(User.email == email).first():
                db.add(
                    User(
                        email=email,
                        full_name=full_name,
                        hashed_password=get_password_hash(password),
                        role=role,
                        is_active=True,
                    )
                )
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    _seed_default_users()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Customer Data Integration & Master Data Management (MDM) Platform",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(customers.router, prefix=settings.API_V1_STR)
app.include_router(ingestion.router, prefix=settings.API_V1_STR)
app.include_router(matching.router, prefix=settings.API_V1_STR)
app.include_router(golden_records.router, prefix=settings.API_V1_STR)
app.include_router(transactions.router, prefix=settings.API_V1_STR)
app.include_router(data_quality.router, prefix=settings.API_V1_STR)
app.include_router(audit.router, prefix=settings.API_V1_STR)
app.include_router(dashboard.router, prefix=settings.API_V1_STR)
