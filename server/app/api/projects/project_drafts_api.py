"""Project-scoped OpenDraft research and writing endpoints."""

import uuid
from datetime import datetime
from typing import Literal, Optional

from app.auth.dependencies import get_required_user
from app.database.database import get_db
from app.database.models import DraftGenerationJob, JobStatus
from app.database.crud.projects.project_crud import project_crud
from app.database.crud.projects.project_paper_crud import project_paper_crud
from app.schemas.user import CurrentUser
from app.tasks.draft_generation import generate_draft_job
from fastapi import APIRouter, BackgroundTasks, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

project_drafts_router = APIRouter()


class CreateDraftRequest(BaseModel):
    project_id: str
    topic: str = Field(min_length=3, max_length=1000)
    academic_level: Literal["bachelor", "master", "phd"] = Field(default="master")
    language: str = Field(default="en")
    citation_style: Literal["apa", "ieee"] = Field(default="apa")
    output_type: Literal["full", "expose"] = Field(default="full")
    paper_ids: list[str] = Field(default_factory=list)


def _can_edit(db: Session, project_id: str, user: CurrentUser) -> bool:
    role = project_crud.get_role_in_project(
        db, project_id=project_id, user=user
    )
    return role in ("admin", "editor")


def _serialize_job(job: DraftGenerationJob) -> dict:
    def iso(value: Optional[datetime]) -> Optional[str]:
        return value.isoformat() if value else None

    return {
        "id": str(job.id),
        "project_id": str(job.project_id),
        "topic": job.topic,
        "academic_level": job.academic_level,
        "language": job.language,
        "citation_style": job.citation_style,
        "output_type": job.output_type,
        "paper_ids": job.paper_ids,
        "status": job.status,
        "status_message": job.status_message,
        "error_message": job.error_message,
        "pdf_url": job.pdf_url,
        "docx_url": job.docx_url,
        "started_at": iso(job.started_at),
        "completed_at": iso(job.completed_at),
        "created_at": iso(job.created_at),
    }


@project_drafts_router.post("")
def create_draft(
    request: CreateDraftRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_required_user),
) -> JSONResponse:
    try:
        project_id = uuid.UUID(request.project_id)
    except ValueError:
        return JSONResponse(status_code=404, content={"message": "Project not found"})

    if not _can_edit(db, str(project_id), current_user):
        return JSONResponse(
            status_code=403,
            content={"message": "You do not have permission to create drafts"},
        )

    project_papers = project_paper_crud.get_all_papers_by_project_id(
        db, project_id=project_id, user=current_user
    )
    by_id = {str(paper.id): paper for paper in project_papers}
    paper_ids = (
        [paper_id for paper_id in request.paper_ids if paper_id in by_id]
        if request.paper_ids
        else [paper_id for paper_id in by_id]
    )

    job = DraftGenerationJob(
        user_id=current_user.id,
        project_id=project_id,
        topic=request.topic.strip(),
        academic_level=request.academic_level,
        language=request.language,
        citation_style=request.citation_style,
        output_type=request.output_type,
        paper_ids=paper_ids,
        status=JobStatus.PENDING,
        status_message="Queued for research",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(generate_draft_job, job.id)
    return JSONResponse(
        status_code=202,
        content={
            "id": str(job.id),
            "status": job.status,
            "message": "Draft generation started",
        },
    )


@project_drafts_router.get("/jobs/{project_id}")
def list_draft_jobs(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_required_user),
) -> JSONResponse:
    try:
        project_uuid = uuid.UUID(project_id)
    except ValueError:
        return JSONResponse(status_code=404, content={"message": "Project not found"})

    role = project_crud.get_role_in_project(
        db, project_id=project_id, user=current_user
    )
    if role is None:
        return JSONResponse(status_code=404, content={"message": "Project not found"})

    jobs = (
        db.query(DraftGenerationJob)
        .filter(DraftGenerationJob.project_id == project_uuid)
        .order_by(DraftGenerationJob.created_at.desc())
        .all()
    )
    return JSONResponse(content={"jobs": [_serialize_job(job) for job in jobs]})


@project_drafts_router.get("/{job_id}")
def get_draft_job(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_required_user),
) -> JSONResponse:
    try:
        job_uuid = uuid.UUID(job_id)
    except ValueError:
        return JSONResponse(status_code=404, content={"message": "Draft not found"})

    job = (
        db.query(DraftGenerationJob)
        .filter(DraftGenerationJob.id == job_uuid)
        .first()
    )
    if not job:
        return JSONResponse(status_code=404, content={"message": "Draft not found"})

    role = project_crud.get_role_in_project(
        db, project_id=str(job.project_id), user=current_user
    )
    if role is None:
        return JSONResponse(status_code=404, content={"message": "Draft not found"})

    return JSONResponse(content=_serialize_job(job))
