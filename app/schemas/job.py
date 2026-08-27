from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SelectorConfig(BaseModel):
    item: str = Field(min_length=1)
    title: str = Field(min_length=1)
    company: str | None = None
    location: str | None = None
    link: str | None = None
    description: str | None = None


class ScrapeRequest(BaseModel):
    source_url: HttpUrl
    additional_urls: list[HttpUrl] = Field(default_factory=list, max_length=20)
    source_name: str = Field(min_length=1, max_length=120)
    selectors: SelectorConfig


class ScrapeQueued(BaseModel):
    run_id: int
    task_id: str
    status: str


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company: str | None
    location: str | None
    url: str
    source: str
    description: str | None
    technologies: list[str]
    experience_level: str | None
    created_at: datetime


class ScrapeRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_name: str
    source_url: str
    status: str
    jobs_found: int
    error: str | None
    created_at: datetime
    finished_at: datetime | None
