import hashlib
import json
from fastapi import APIRouter, Depends, HTTPException, Query, status
from redis.exceptions import RedisError
from rq import Retry
from rq.job import Job as RQJob
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.job import Job
from app.models.scrape_run import ScrapeRun
from app.queue import queue, redis_connection
from app.schemas.job import JobOut, ScrapeQueued, ScrapeRequest, ScrapeRunOut
from app.services.cache import get_json, set_json

router = APIRouter()


@router.post("/scrape", response_model=ScrapeQueued, status_code=status.HTTP_202_ACCEPTED)
def queue_scrape(payload: ScrapeRequest, db: Session = Depends(get_db)) -> ScrapeQueued:
    run = ScrapeRun(
        source_name=payload.source_name,
        source_url=str(payload.source_url),
        status="queued",
        jobs_found=0,
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    task = queue.enqueue(
        "app.tasks.scrape_job_board",
        run.id,
        str(payload.source_url),
        [str(url) for url in payload.additional_urls],
        payload.source_name,
        payload.selectors.model_dump(),
        job_timeout=300,
        result_ttl=3600,
        retry=Retry(max=3, interval=[2, 5, 10]),
    )
    return ScrapeQueued(run_id=run.id, task_id=task.id, status="queued")


@router.get("/tasks/{task_id}")
def task_status(task_id: str) -> dict:
    try:
        task = RQJob.fetch(task_id, connection=redis_connection)
    except Exception as exc:
        raise HTTPException(status_code=404, detail="Task not found") from exc
    return {
        "id": task.id,
        "status": task.get_status(refresh=True),
        "result": task.result if task.is_finished else None,
        "error": task.exc_info.splitlines()[-1] if task.is_failed and task.exc_info else None,
    }


@router.get("/runs/{run_id}", response_model=ScrapeRunOut)
def get_run(run_id: int, db: Session = Depends(get_db)) -> ScrapeRun:
    run = db.get(ScrapeRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Scrape run not found")
    return run


@router.get("/jobs", response_model=list[JobOut])
def list_jobs(
    q: str | None = None,
    technology: str | None = None,
    location: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    cache_payload = {"q": q, "technology": technology, "location": location, "limit": limit, "offset": offset}
    cache_key = "jobpulse:jobs:" + hashlib.sha256(json.dumps(cache_payload, sort_keys=True).encode()).hexdigest()
    try:
        cached = get_json(cache_key)
        if cached is not None:
            return cached
    except RedisError:
        pass

    stmt = select(Job).order_by(Job.created_at.desc())
    if q:
        pattern = f"%{q}%"
        stmt = stmt.where(or_(Job.title.ilike(pattern), Job.company.ilike(pattern), Job.description.ilike(pattern)))
    if location:
        stmt = stmt.where(Job.location.ilike(f"%{location}%"))
    if technology:
        stmt = stmt.where(Job.technologies.contains([technology.lower()]))
    jobs = list(db.scalars(stmt.limit(limit).offset(offset)).all())
    payload = [JobOut.model_validate(job).model_dump(mode="json") for job in jobs]
    try:
        set_json(cache_key, payload)
    except RedisError:
        pass
    return payload
