"""
exp_tracker.utils.decorators
============================

装饰器示例：
- timed：记录函数执行耗时
- log_calls：记录函数被调用

关键点：
- functools.wraps 保留原函数的 __name__、__doc__、类型签名信息。
- 装饰器是“接收函数、返回新函数”的高阶函数。
- 参数化装饰器是“接收参数、返回装饰器”的函数（examples 里有 retry 示例）。
"""

from __future__ import annotations

import logging
from functools import wraps
from time import perf_counter
from typing import Callable, ParamSpec, TypeVar

# ParamSpec 用来保留被装饰函数的参数类型
P = ParamSpec("P")
# TypeVar 用来保留被装饰函数的返回类型
R = TypeVar("R")


def timed(func: Callable[P, R]) -> Callable[P, R]:
    """打印函数执行耗时（毫秒）。

    用法：

        @timed
        def add_experiment(...):
            ...
    """

    # 用函数所在模块的 logger，日志里能看出是哪个模块
    logger = logging.getLogger(func.__module__)

    # wraps 保留原函数元信息，避免所有装饰后的函数都叫 wrapper
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        # perf_counter 是高精度计时器，适合测短耗时
        start = perf_counter()
        try:
            # 正常执行原函数
            return func(*args, **kwargs)
        finally:
            # finally 保证函数抛异常时也能记录耗时
            elapsed_ms = (perf_counter() - start) * 1000
            logger.info("%s took %.2f ms", func.__name__, elapsed_ms)

    return wrapper


def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    """在 DEBUG 级别记录函数被调用。

    只记录函数名，不记录参数，避免把敏感信息写进日志。
    """

    logger = logging.getLogger(func.__module__)

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.debug("calling %s", func.__name__)
        return func(*args, **kwargs)

    return wrapper
