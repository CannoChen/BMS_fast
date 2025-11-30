import os

try:
    from celery import Celery  # type: ignore
except Exception:
    Celery = None


def get_celery() -> Celery | None:
    if Celery is None:
        return None
    broker = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    backend = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    return Celery("bms", broker=broker, backend=backend)

