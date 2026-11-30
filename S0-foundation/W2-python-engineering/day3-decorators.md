# Day 3 · 装饰器

> 阶段：S0 地基期 · W2 第 3 天
> 日期：2026-11-25（周三）
> 今日交付：`utils/decorators.py`（timed / log_calls）；service 上至少两处真实调用

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾类型标注/mypy | 口述昨天改了什么 |
| 0:15 - 1:00 | 装饰器心智模型 + 最小例子 | 手写一个装饰器 |
| 1:00 - 1:40 | `functools.wraps` + `timed` | `timed` 可运行 |
| 1:40 - 2:10 | 参数化装饰器 `retry` | 理解三层函数 |
| 2:10 - 2:40 | 装饰器叠加 + 用到 service | `@timed` 真实调用 |
| 2:40 - 3:00 | 跑测试 + 提交 | 全绿 + commit |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. 装饰器是什么

装饰器是**接收函数、返回新函数**的高阶函数：

```python
def decorator(func):
    def wrapper(*args, **kwargs):
        # 在调用原函数前后做点事
        return func(*args, **kwargs)
    return wrapper


@decorator
def hello():
    print("hello")


# 等价于：
# hello = decorator(hello)
```

`@decorator` 只是语法糖。理解这三步：

1. 定义 `decorator(func)`。
2. 在 `decorator` 里定义 `wrapper`。
3. `wrapper` 里调用 `func`，前后加逻辑，最后 `return wrapper`。

---

## 2. 不加 `functools.wraps` 会怎样

```python
def bad_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


@bad_decorator
def documented():
    """这个 docstring 会丢。"""


print(documented.__name__)   # wrapper
print(documented.__doc__)    # None
```

所有被装饰的函数都变成 `wrapper`，调试、日志、IDE 跳转都会混乱。

正确做法：

```python
from functools import wraps


def good_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper
```

`@wraps(func)` 会复制 `__name__`、`__doc__`、`__module__`、`__annotations__` 等元信息。

---

## 3. 计时装饰器 `timed`

```python
from __future__ import annotations

import logging
from functools import wraps
from time import perf_counter
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def timed(func: Callable[P, R]) -> Callable[P, R]:
    """记录函数执行耗时（毫秒）。"""

    logger = logging.getLogger(func.__module__)

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (perf_counter() - start) * 1000
            logger.info("%s took %.2f ms", func.__name__, elapsed_ms)

    return wrapper
```

关键点：

- `perf_counter()` 是高精度计时器，适合短耗时；不要用 `time.time()`（系统时间可能跳变）。
- `finally` 保证函数抛异常时也记录耗时。
- `ParamSpec` / `TypeVar` 保留被装饰函数的参数和返回类型，mypy 不会把签名吃掉。
- `logger = logging.getLogger(func.__module__)` 让日志归属到原函数所在模块。

---

## 4. 日志装饰器 `log_calls`

```python
def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    logger = logging.getLogger(func.__module__)

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.debug("calling %s", func.__name__)
        return func(*args, **kwargs)

    return wrapper
```

不要记录参数：

- 参数可能包含密钥、用户数据。
- 参数可能很大（模型、张量）。
- 日志体积会爆炸。

只记录函数名/耗时/结果状态，细节用 DEBUG 级别。

---

## 5. 参数化装饰器 `retry`

参数化装饰器是“三层函数”：

```python
def retry(times: int, delay: float):
    """第一层：接收装饰器参数，返回 decorator。"""

    def decorator(func):
        """第二层：接收函数，返回 wrapper。"""

        @wraps(func)
        def wrapper(*args, **kwargs):
            """第三层：真正执行的 wrapper。"""
            last_error = None

            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except RuntimeError as exc:
                    last_error = exc
                    if attempt < times:
                        time.sleep(delay)

            raise last_error

        return wrapper

    return decorator


@retry(times=3, delay=0.1)
def flaky_task():
    ...
```

记忆：

```text
retry(times=3)      -> decorator
decorator(func)     -> wrapper
wrapper(...)        -> 真正执行
```

---

## 6. 装饰器叠加顺序

```python
@timed
@log_calls
def work():
    ...

# 等价于：
# work = timed(log_calls(work))
```

调用顺序：

```text
timed.wrapper -> log_calls.wrapper -> 原函数
```

越靠近函数的装饰器越先“包裹”函数；越上面的装饰器越外层。选择顺序时问：

- 计时想包含日志开销吗？想 → `@timed` 在外层。
- 日志想记录计时结果吗？想 → `@log_calls` 在外层。

W2 不需要复杂叠加；知道顺序即可。

---

## 7. 用到 service 上

在 `exp_tracker/service.py`：

```python
from .utils.decorators import timed


class ExperimentService:
    @timed
    def add_experiment(self, ...) -> Experiment:
        ...

    @timed
    def summary(self) -> Summary:
        ...
```

注意：

- 装饰器写在 `def` 上面，`@classmethod` / `@staticmethod` 的顺序要小心：

  ```python
  class Demo:
      @classmethod
      @timed
      def create(cls): ...
  ```

  这里 `timed` 先包裹函数，`classmethod` 再把它变成类方法；顺序反了会报错或行为不对。W2 只装饰实例方法，不踩这个坑。

- `@timed` 记录的是“方法执行耗时”，包含 `self` 参数但不用显式处理。

运行测试：

```bash
# cd：进入项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v
```

其中 `test_timed_preserves_function_name` 会验证 `@wraps` 是否保留了 `add_experiment` 的名字。

---

## 8. 跑示例

```bash
# cd：进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 运行装饰器示例
python3 examples/day3_decorators.py
```

示例覆盖：`timed`、`log_calls`、`retry`、叠加顺序、不用 `wraps` 的后果。

---

## 9. 提交

```bash
# git add：暂存 utils 和 service
git add exp_tracker/utils exp_tracker/service.py

# git commit：提交
# -m：提交说明
git commit -m "feat: add timed/log_calls decorators and use them in service"
```

---

## 10. 明日预告

Day 4 上下文管理器：

- `with` 的进入/退出
- `__enter__` / `__exit__`
- `contextlib.contextmanager`
- `atomic_write` 重构 storage 写入

---

## 11. 复盘问答

> 这些问题来自装饰器练习。先自己答，再看解析。

### Q1. 为什么一定要用 `functools.wraps`？

不用 `wraps` 时，被装饰函数的元信息会变成 wrapper 的：

```python
@bad_decorator
def documented(): ...
print(documented.__name__)  # wrapper
print(documented.__doc__)   # None
```

后果：

- 日志里全是 `wrapper`，不知道是哪个函数。
- IDE 跳转/签名提示失效。
- `inspect.signature`、pytest 用例名、mypy 的类型信息都可能混乱。

`@wraps(func)` 复制 `__name__`、`__doc__`、`__module__`、`__annotations__` 等，是生产代码的默认要求。

### Q2. 装饰器会不会让函数变慢？

每次调用多一层 Python 函数调用，开销通常是微秒级；相比 I/O、JSON 解析、模型推理可以忽略。

但不要在热循环里叠加十几个装饰器；也不要在装饰器里做重 I/O（读文件、发请求）。装饰器适合横切关注点：日志、计时、重试、权限、缓存。

### Q3. `@timed` 应该放在 `@classmethod` 上面还是下面？

顺序不同，语义不同：

```python
class Demo:
    @classmethod
    @timed
    def create(cls): ...
```

- 先 `timed(create)` 得到普通函数，再 `classmethod(...)` 包装成类方法。正确。
- 反过来：

  ```python
  @timed
  @classmethod
  def create(cls): ...
  ```

  `timed` 收到的是 `classmethod` 对象，不是普通函数，调用/类型都会出问题。

规则：`@classmethod` / `@staticmethod` 通常放在最外层（最上面），普通装饰器放里面。W2 只装饰实例方法，避免这个坑。

### Q4. 参数化装饰器为什么要写三层函数？

因为要分两步接收参数：

```text
retry(times=3)      -> 接收装饰器参数，返回 decorator
decorator(func)     -> 接收被装饰函数，返回 wrapper
wrapper(*args)      -> 真正执行
```

第一层不能直接接收 `func`，否则 `@retry(times=3)` 会把 `times=3` 当成函数。三层结构是标准写法。

### Q5. 装饰器能装饰类吗？

可以。类装饰器接收类，返回新类：

```python
def add_repr(cls):
    cls.__repr__ = lambda self: f"<{cls.__name__}>"
    return cls
```

但 W2 不需要；先把函数装饰器用熟。类装饰器常用于注册、ORM、dataclass 内部实现。

### Q6. 日志装饰器应该记录参数吗？

默认不要。参数可能包含：

- 密钥/token/密码
- 用户隐私数据
- 大对象（张量、模型、文件句柄）

如果确实要记录，先脱敏、截断长度，并放在 DEBUG 级别。W2 的 `log_calls` 只记录函数名。

### Q7. `@timed` 能用于异步函数吗？

不能直接用。异步函数返回协程，`timed` 计时的只是“创建协程”的时间，不是实际执行时间。需要异步装饰器：

```python
async def timed_async(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return await func(*args, **kwargs)
        finally:
            ...
    return wrapper
```

W2 不涉及 async；知道“同步装饰器不能直接包 async 函数”即可。

### Q8. 装饰器里抛异常，原函数的异常会怎样？

装饰器不捕获异常时，异常原样传播；`finally` 里的清理仍会执行。`@timed` 用 `try/finally`，所以函数抛异常也会记录耗时，异常继续抛给调用方。

如果装饰器用 `except Exception: pass` 吞掉异常，调用方会以为成功——这是严重错误。装饰器只做“附加行为”，不要改变异常语义。
