# Suggested Git workflow

Build the project with feature branches rather than one giant commit. Example sequence:

1. `feat/bootstrap-fastapi`
2. `feat/postgres-models`
3. `feat/html-scraper`
4. `feat/redis-rq-worker`
5. `feat/job-search-cache`
6. `test/core-services`
7. `docs/readme`

For each branch: commit meaningful changes, push, open a Pull Request, review the diff, then merge into `main`.
