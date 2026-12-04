from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_roles
from app.database.session import get_db
from app.models import IngestionJob, User
from app.schemas.schemas import IngestionJobOut
from app.services.ingestion_service import ingest_file

router = APIRouter(prefix="/ingestion", tags=["Data Ingestion"])


@router.post("/upload", response_model=IngestionJobOut, status_code=status.HTTP_201_CREATED)
async def upload_file(
    source_system: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("Admin", "Data Analyst")),
):
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required.")
    content = await file.read()
    try:
        job = ingest_file(db, file.filename, content, source_system)
        return job
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/jobs", response_model=list[IngestionJobOut])
def list_jobs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(IngestionJob).order_by(desc(IngestionJob.created_at)).limit(100).all()


@router.get("/jobs/{job_id}", response_model=IngestionJobOut)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingestion job not found")
    return job
