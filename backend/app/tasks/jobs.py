from typing import Dict, Any

from .celery_app import get_celery


celery = get_celery()


if celery:
    @celery.task(name="bms.alert")
    def alert(payload: Dict[str, Any]) -> bool:
        return True


def send_alert(payload: Dict[str, Any]) -> bool:
    if celery:
        alert.delay(payload)  # type: ignore
        return True
    return True
