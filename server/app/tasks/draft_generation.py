"""Background execution for OpenDraft research and thesis generation."""

import logging
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

from app.database.database import SessionLocal
from app.database.models import DraftGenerationJob, JobStatus
from app.database.crud.projects.project_paper_crud import project_paper_crud
from app.helpers.s3 import s3_service
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def _update_job(
    db: Session,
    job: DraftGenerationJob,
    *,
    status: str | None = None,
    status_message: str | None = None,
    error_message: str | None = None,
    pdf_object_key: str | None = None,
    pdf_url: str | None = None,
    docx_object_key: str | None = None,
    docx_url: str | None = None,
    started: bool = False,
    completed: bool = False,
) -> None:
    if status is not None:
        job.status = status
    if status_message is not None:
        job.status_message = status_message
    if error_message is not None:
        job.error_message = error_message
    if pdf_object_key is not None:
        job.pdf_object_key = pdf_object_key
    if pdf_url is not None:
        job.pdf_url = pdf_url
    if docx_object_key is not None:
        job.docx_object_key = docx_object_key
    if docx_url is not None:
        job.docx_url = docx_url
    if started:
        job.started_at = datetime.now(timezone.utc)
    if completed:
        job.completed_at = datetime.now(timezone.utc)
    db.commit()


def generate_draft_job(job_id: UUID) -> None:
    """Run OpenDraft in an independent database session."""
    db = SessionLocal()
    job = db.query(DraftGenerationJob).filter(DraftGenerationJob.id == job_id).first()
    if not job:
        db.close()
        return

    try:
        _update_job(
            db,
            job,
            status=JobStatus.RUNNING,
            status_message="Researching sources and preparing the outline",
            started=True,
        )

        from draft_generator import generate_draft

        with tempfile.TemporaryDirectory(prefix="opendraft-") as temp_dir:
            context_files = []
            selected = set(job.paper_ids or [])
            papers = project_paper_crud.get_all_papers_by_project_id(
                db,
                project_id=job.project_id,
                user=SimpleNamespace(id=job.user_id),
            )
            if selected:
                papers = [paper for paper in papers if str(paper.id) in selected]
            for index, paper in enumerate(papers):
                s3_object_key = getattr(paper, "s3_object_key", None)
                if not s3_object_key:
                    continue
                try:
                    pdf_bytes = s3_service.download_file_to_bytes(s3_object_key)
                    context_path = Path(temp_dir) / f"source-{index + 1}.pdf"
                    context_path.write_bytes(pdf_bytes)
                    context_files.append(context_path)
                except Exception:
                    logger.exception(
                        "Could not add project paper %s to OpenDraft context",
                        paper.id,
                    )

            pdf_path, docx_path = generate_draft(
                topic=job.topic,
                language=job.language,
                academic_level=job.academic_level,
                output_dir=Path(temp_dir),
                skip_validation=True,
                verbose=False,
                output_type=job.output_type,
                citation_style=job.citation_style,
                context_files=context_files,
            )

            pdf_object_key, pdf_url = s3_service.upload_any_file(
                str(pdf_path),
                f"{job.id}-draft.pdf",
                "application/pdf",
            )
            docx_object_key, docx_url = s3_service.upload_any_file(
                str(docx_path),
                f"{job.id}-draft.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )

        _update_job(
            db,
            job,
            status=JobStatus.COMPLETED,
            status_message="Draft ready",
            pdf_object_key=pdf_object_key,
            pdf_url=pdf_url,
            docx_object_key=docx_object_key,
            docx_url=docx_url,
            completed=True,
        )
    except Exception as exc:
        logger.exception("OpenDraft generation job %s failed", job_id)
        _update_job(
            db,
            job,
            status=JobStatus.FAILED,
            status_message="Draft generation failed",
            error_message=str(exc),
            completed=True,
        )
    finally:
        db.close()
