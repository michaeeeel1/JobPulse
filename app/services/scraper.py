import asyncio
from urllib.parse import urljoin
import httpx
from bs4 import BeautifulSoup
from app.core.config import settings
from app.schemas.job import SelectorConfig
from app.services.url_safety import assert_public_http_url

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


async def fetch_html(client: httpx.AsyncClient, url: str, attempts: int = 3) -> str:
    assert_public_http_url(url)
    for attempt in range(attempts):
        response = await client.get(url)
        if response.status_code not in RETRYABLE_STATUS_CODES:
            response.raise_for_status()
            return response.text

        if attempt == attempts - 1:
            response.raise_for_status()

        retry_after = response.headers.get("Retry-After")
        try:
            delay = min(float(retry_after), 10.0) if retry_after else 0.5 * (2**attempt)
        except ValueError:
            delay = 0.5 * (2**attempt)
        await asyncio.sleep(delay)

    raise RuntimeError("unreachable")


def _text(card, selector: str | None) -> str | None:
    if not selector:
        return None
    node = card.select_one(selector)
    return node.get_text(" ", strip=True) if node else None


def parse_jobs(html: str, base_url: str, selectors: SelectorConfig) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    output: list[dict] = []
    for card in soup.select(selectors.item):
        title_node = card.select_one(selectors.title)
        if not title_node:
            continue
        link_node = card.select_one(selectors.link) if selectors.link else title_node.find("a")
        href = link_node.get("href") if link_node and link_node.has_attr("href") else None
        if not href:
            continue
        output.append(
            {
                "title": title_node.get_text(" ", strip=True),
                "company": _text(card, selectors.company),
                "location": _text(card, selectors.location),
                "description": _text(card, selectors.description),
                "url": urljoin(base_url, href),
            }
        )
    return output


async def scrape_pages(urls: list[str], selectors: SelectorConfig) -> list[dict]:
    timeout = httpx.Timeout(settings.request_timeout_seconds)
    headers = {"User-Agent": settings.user_agent, "Accept": "text/html,application/xhtml+xml"}
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, headers=headers) as client:
        html_pages = await asyncio.gather(*(fetch_html(client, url) for url in urls))

    jobs: list[dict] = []
    for url, html in zip(urls, html_pages, strict=True):
        jobs.extend(parse_jobs(html, url, selectors))
    return jobs
