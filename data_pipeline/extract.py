import logging
import time
from typing import Any, Callable

from starter.api.dott_api import GBFSError, get_vehicles
from starter.api.weather_api import WeatherAPIError, get_current_weather

log = logging.getLogger(__name__)
RETRYABLE = (GBFSError, WeatherAPIError)


def with_retries(func: Callable[[], Any], attempts: int = 3, delay: float = 2.0,
                 sleep: Callable[[float], None] = time.sleep) -> Any:
    last = None
    for i in range(1, attempts + 1):
        try:
            return func()
        except RETRYABLE as exc:
            last = exc
            log.warning("Tentative %d/%d echouee: %s", i, attempts, exc)
            if i < attempts:
                sleep(delay * i)
    raise last


def extract_vehicles(**kw) -> list[dict]:
    return with_retries(get_vehicles, **kw)


def extract_weather(**kw) -> dict:
    return with_retries(get_current_weather, **kw)