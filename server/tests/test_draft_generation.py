from datetime import datetime, timezone
from types import ModuleType
from uuid import uuid4

from pydantic import ValidationError

from app.api.projects.project_drafts_api import CreateDraftRequest, _serialize_job
from app.database.models import DraftGenerationJob, JobStatus
from app.tasks import draft_generation


def test_draft_job_serialization():
    job = DraftGenerationJob(
        id=uuid4(),
        project_id=uuid4(),
        topic="Climate adaptation",
        academic_level="master",
        language="en",
        citation_style="apa",
        output_type="full",
        paper_ids=[],
        status=JobStatus.COMPLETED,
        status_message="Draft ready",
        pdf_url="https://example.test/draft.pdf",
        docx_url="https://example.test/draft.docx",
        created_at=datetime.now(timezone.utc),
    )

    payload = _serialize_job(job)

    assert payload["topic"] == "Climate adaptation"
    assert payload["status"] == "completed"
    assert payload["pdf_url"].endswith("draft.pdf")
    assert payload["docx_url"].endswith("draft.docx")


def test_create_draft_request_rejects_invalid_options():
    base = {
        "project_id": str(uuid4()),
        "topic": "Climate adaptation",
    }

    for field, invalid in (
        ("academic_level", "undergraduate"),
        ("citation_style", "chicago"),
        ("output_type", "outline"),
    ):
        try:
            CreateDraftRequest(**{**base, field: invalid})
            raise AssertionError(f"{field} accepted invalid value")
        except ValidationError:
            pass


def test_generate_draft_job_records_background_failure(monkeypatch):
    job_id = uuid4()
    job = DraftGenerationJob(
        id=job_id,
        project_id=uuid4(),
        user_id=uuid4(),
        topic="Climate adaptation",
        academic_level="master",
        language="en",
        citation_style="apa",
        output_type="full",
        paper_ids=[],
        status=JobStatus.PENDING,
    )

    class FakeSession:
        def query(self, model):
            assert model is DraftGenerationJob
            return self

        def filter(self, expression):
            return self

        def first(self):
            return job

        def commit(self):
            return None

        def close(self):
            return None

    monkeypatch.setattr(draft_generation, "SessionLocal", lambda: FakeSession())

    import sys

    missing_draft_generator = ModuleType("draft_generator")
    monkeypatch.setitem(
        sys.modules,
        "draft_generator",
        missing_draft_generator,
    )

    draft_generation.generate_draft_job(job_id)

    assert job.status == JobStatus.FAILED
    assert job.status_message == "Draft generation failed"
    assert job.error_message
