"""
Day 3 示例：装饰器。

运行方式（在 W2 目录下）：

    python3 examples/day3_decorators.py

覆盖：
- 函数装饰器：timed / log_calls
- functools.wraps 保留函数元信息
- 参数化装饰器：retry(times=..., delay=...)
- 装饰器叠加顺序
- 类方法上的装饰器（project 的 service 用了 @timed）
"""

from __future__ import annotations

import logging
import time
from functools import wraps
from typing import Callable, ParamSpec, TypeVar

# 配置日志：DEBUG 级别，输出到终端
logging.basicConfig(
    level=logging.DEBUG,
    format="%(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("decorators_demo")

P = ParamSpec("P")
R = TypeVar("R")


# ----------------------------------------------------------------------
# 1. 计时装饰器
# ----------------------------------------------------------------------
def timed(func: Callable[P, R]) -> Callable[P, R]:
    """记录函数执行耗时。"""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.info("%s took %.2f ms", func.__name__, elapsed_ms)

    return wrapper


@timed
def slow_add(a: int, b: int) -> int:
    """故意 sleep 10ms，让计时结果可见。"""
    time.sleep(0.01)
    return a + b


print("1. timed")
print("  result =", slow_add(1, 2))
print("  函数名仍然是:", slow_add.__name__)  # wraps 保留
print("  文档字符串仍然是:", slow_add.__doc__)
print()


# ----------------------------------------------------------------------
# 2. 日志装饰器
# ----------------------------------------------------------------------
def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    """在 DEBUG 级别记录函数被调用。"""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.debug("calling %s", func.__name__)
        return func(*args, **kwargs)

    return wrapper


@log_calls
def greet(name: str) -> str:
    return f"hello, {name}"


print("2. log_calls")
print("  ", greet("ai infra"))
print()


# ----------------------------------------------------------------------
# 3. 参数化装饰器：retry
# ----------------------------------------------------------------------
def retry(times: int, delay: float) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """返回一个装饰器；被装饰函数失败时最多重试 times 次。

    结构：
    - retry(times, delay) 接收参数，返回 decorator
    - decorator(func) 接收函数，返回 wrapper
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_error: Exception | None = None

            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except RuntimeError as exc:
                    last_error = exc
                    logger.warning(
                        "%s failed (attempt %d/%d): %s",
                        func.__name__,
                        attempt,
                        times,
                        exc,
                    )
                    if attempt < times:
                        time.sleep(delay)

            # 所有尝试都失败：抛出最后一次异常
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator


_flaky_counter = 0


@retry(times=3, delay=0.01)
def flaky_task() -> str:
    """前两次失败，第三次成功。"""
    global _flaky_counter
    _flaky_counter += 1
    if _flaky_counter < 3:
        raise RuntimeError(f"temporary failure #{_flaky_counter}")
    return "ok"


print("3. retry")
print("  result =", flaky_task())
print()


# ----------------------------------------------------------------------
# 4. 装饰器叠加顺序
# ----------------------------------------------------------------------
@timed
@log_calls
def stacked(x: int) -> int:
    """等价于 timed(log_calls(stacked))。

    调用顺序：timed.wrapper -> log_calls.wrapper -> 原函数。
    """
    return x * 2


print("4. 装饰器叠加")
print("  result =", stacked(21))
print()


# ----------------------------------------------------------------------
# 5. 反例：不用 wraps 会怎样
# ----------------------------------------------------------------------
def bad_decorator(func: Callable[P, R]) -> Callable[P, R]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


@bad_decorator
def documented() -> None:
    """这个 docstring 会丢。"""


print("5. 不用 wraps 的后果")
print("  __name__ =", documented.__name__)   # wrapper
print("  __doc__ =", documented.__doc__)     # None
print("  所以生产代码一律用 @wraps。")
