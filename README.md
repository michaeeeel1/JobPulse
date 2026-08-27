# JobPulse

JobPulse is a small production-style Python service for collecting job listings from configurable HTML sources, normalizing the data, storing it in PostgreSQL, and exposing it through a FastAPI REST API.

The project is intentionally designed around the skills commonly expected from a Python intern: HTTP, scraping, data processing, background workers, Redis, PostgreSQL, testing, Docker, and Git-friendly modular architecture.

## Architecture

```text
Client
  |
  v
FastAPI API  ----> Redis cache
  |
  +---- enqueue ----> Redis / RQ ----> Worker ----> HTTP scraper
                                           |
                                           v
                                      PostgreSQL
```

## Features

- FastAPI REST API with Swagger docs
- Configurable HTML job-board scraper using CSS selectors
- Async HTTP fetching with `httpx`
- Background processing with Redis + RQ
- PostgreSQL persistence via SQLAlchemy 2.x
- Job normalization and technology extraction
- Duplicate protection by canonical job URL
- Redis response cache with invalidation after imports
- Task and scrape-run status endpoints
- Alembic migrations
- Pytest test suite
- Docker Compose for API, worker, PostgreSQL and Redis
- SSRF protection for scraper URLs (private/local addresses are rejected)

## Quick start with Docker

1. Copy environment variables:

```bash
cp .env.example .env
```

2. Start everything:

```bash
docker compose up --build
```

3. Open Swagger:

```text
http://localhost:8000/docs
```

## Main API flow

### 1. Queue a scrape

`POST /api/v1/scrape`

```json
{
  "source_url": "https://example-job-board.com/jobs",
  "additional_urls": ["https://example-job-board.com/jobs?page=2"],
  "source_name": "Example board",
  "selectors": {
    "item": ".job-card",
    "title": ".title",
    "company": ".company",
    "location": ".location",
    "link": "a.details",
    "description": ".description"
  }
}
```

Response:

```json
{
  "run_id": 1,
  "task_id": "rq-job-id",
  "status": "queued"
}
```

### 2. Check background task

`GET /api/v1/tasks/{task_id}`

### 3. Check scrape run

`GET /api/v1/runs/{run_id}`

### 4. Search jobs

`GET /api/v1/jobs?technology=python&location=chisinau&q=intern`

## Local development without Docker

You still need PostgreSQL and Redis running locally.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Run a worker in another terminal:

```bash
rq worker --url redis://localhost:6379/0 jobpulse
```

## Tests

```bash
pytest -q
```

The unit suite is intentionally independent of external job boards. Scraper behavior is tested against local HTML fixtures.

## Notes about scraping

JobPulse is a technical demonstration. Before scraping a real website, check its Terms of Service and robots policy, use sensible request rates, and prefer an official API when one exists.

## What this project demonstrates

- Python application structure beyond a single script
- I/O-bound concurrency with async HTTP
- Queue/worker architecture
- REST API design and validation
- ORM/database work and migrations
- Caching and cache invalidation
- Failure handling, retries and task status
- Basic application security for user-supplied URLs
- Automated tests and containerized local environment
