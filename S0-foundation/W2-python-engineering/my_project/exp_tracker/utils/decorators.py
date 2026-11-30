from __future__ import annotations

import logging
from functools import wraps
from time import perf_counter
from typing import TypeVar,Callable,ParamSpec

P = ParamSpec("P")
R = TypeVar("R")

def timed(func: Callable[P, R]) -> Callable[P, R]:
    logger = logging.getLogger(func.__module__)

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            end = perf_counter()
            logger.info(f"{func.__name__} took {(end - start)*1000} ms")

    return wrapper

def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    logger = logging.getLogger(func.__module__)

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.debug(f"{func.__name__} called")
        return func(*args, **kwargs)

    return wrapper