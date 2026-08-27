import re
from dataclasses import dataclass

TECHNOLOGIES = {
    "python": ("python",),
    "fastapi": ("fastapi",),
    "django": ("django",),
    "flask": ("flask",),
    "sql": (" sql ", "sql,"),
    "postgresql": ("postgresql", "postgres"),
    "redis": ("redis",),
    "docker": ("docker",),
    "kubernetes": ("kubernetes", "k8s"),
    "pandas": ("pandas",),
    "numpy": ("numpy",),
    "scikit-learn": ("scikit-learn", "sklearn"),
    "pytorch": ("pytorch",),
    "tensorflow": ("tensorflow",),
    "java": ("java",),
    "javascript": ("javascript",),
    "typescript": ("typescript",),
    "golang": ("golang", " go "),
}


@dataclass(slots=True)
class NormalizedJob:
    title: str
    company: str | None
    location: str | None
    url: str
    source: str
    description: str | None
    technologies: list[str]
    experience_level: str | None


def clean_space(value: str | None) -> str | None:
    if not value:
        return None
    return re.sub(r"\s+", " ", value).strip() or None


def extract_technologies(*parts: str | None) -> list[str]:
    haystack = " " + " ".join(p or "" for p in parts).lower() + " "
    found: list[str] = []
    for canonical, aliases in TECHNOLOGIES.items():
        if any(alias in haystack for alias in aliases):
            found.append(canonical)
    return found


def infer_experience(title: str, description: str | None) -> str | None:
    text = f"{title} {description or ''}".lower()
    if any(word in text for word in ("intern", "internship", "trainee", "стаж")):
        return "internship"
    if any(word in text for word in ("junior", "entry level", "entry-level")):
        return "junior"
    if any(word in text for word in ("senior", "lead", "principal")):
        return "senior"
    if "middle" in text or "mid-level" in text:
        return "middle"
    return None


def normalize_job(raw: dict, source: str) -> NormalizedJob:
    title = clean_space(raw.get("title")) or "Untitled role"
    company = clean_space(raw.get("company"))
    location = clean_space(raw.get("location"))
    description = clean_space(raw.get("description"))
    return NormalizedJob(
        title=title,
        company=company,
        location=location,
        url=raw["url"],
        source=source,
        description=description,
        technologies=extract_technologies(title, description),
        experience_level=infer_experience(title, description),
    )
