from app.schemas.job import SelectorConfig
from app.services.scraper import parse_jobs

HTML = """
<html><body>
  <article class="job-card">
    <h2 class="title"><a href="/jobs/python-intern">Python Intern</a></h2>
    <div class="company">Acme</div>
    <span class="location">Chisinau</span>
    <p class="description">FastAPI, PostgreSQL and Docker.</p>
  </article>
</body></html>
"""


def test_parse_jobs():
    selectors = SelectorConfig(
        item=".job-card",
        title=".title",
        company=".company",
        location=".location",
        link=".title a",
        description=".description",
    )
    jobs = parse_jobs(HTML, "https://jobs.example.com/list", selectors)
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Python Intern"
    assert jobs[0]["url"] == "https://jobs.example.com/jobs/python-intern"
