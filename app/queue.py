from redis import Redis
from rq import Queue
from app.core.config import settings

redis_connection = Redis.from_url(settings.redis_url)
queue = Queue("jobpulse", connection=redis_connection, default_timeout=300)
