import asyncio
from dataclasses import asdict
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.db.session import SessionLocal
from app.models.job import Job
from app.models.scrape_run import ScrapeRun
from app.schemas.job import SelectorConfig
from app.services.cache import invalidate_job_lists
from app.services.normalizer import normalize_job
from app.services.scraper import scrape_pages


def scrape_job_board(run_id: int, source_url: str, additional_urls: list[str], source_name: str, selectors: dict) -> dict:
    db = SessionLocal()
    run = db.get(ScrapeRun, run_id)
    if not run:
        db.close()
        raise ValueError(f"ScrapeRun {run_id} not found")

    run.status = "running"
    db.commit()

    inserted = 0
    try:
        raw_jobs = asyncio.run(scrape_pages([source_url, *additional_urls], SelectorConfig.model_validate(selectors)))
        for raw in raw_jobs:
            normalized = normalize_job(raw, source_name)
            if db.scalar(select(Job.id).where(Job.url == normalized.url)):
                continue
            db.add(Job(**asdict(normalized)))
            try:
                db.commit()
                inserted += 1
            except IntegrityError:
                db.rollback()

        run = db.get(ScrapeRun, run_id)
        run.status = "completed"
        run.jobs_found = inserted
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
        invalidate_job_lists()
        return {"run_id": run_id, "jobs_inserted": inserted}
    except Exception as exc:
        db.rollback()
        run = db.get(ScrapeRun, run_id)
        if run:
            run.status = "failed"
            run.error = str(exc)[:2000]
            run.finished_at = datetime.now(timezone.utc)
            db.commit()
        raise
    finally:
        db.close()
