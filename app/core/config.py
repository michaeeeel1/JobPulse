from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "JobPulse"
    database_url: str = "postgresql+psycopg://jobpulse:jobpulse@localhost:5432/jobpulse"
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 60
    request_timeout_seconds: float = 15.0
    user_agent: str = "JobPulse/1.0 (+learning-project)"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
