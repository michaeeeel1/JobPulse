from app.services.normalizer import clean_space, extract_technologies, infer_experience


def test_clean_space():
    assert clean_space("  Python   Developer \n") == "Python Developer"


def test_extract_technologies():
    result = extract_technologies("Python Intern", "FastAPI, PostgreSQL, Docker and Redis")
    assert {"python", "fastapi", "postgresql", "docker", "redis"}.issubset(result)


def test_infer_experience():
    assert infer_experience("Python Intern", None) == "internship"
    assert infer_experience("Junior Data Engineer", None) == "junior"
