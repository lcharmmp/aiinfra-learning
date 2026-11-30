# 装饰器 / 上下文管理器一页纸

---

## 装饰器

### 最小模板

```python
from functools import wraps

def decorator(func):
    @wraps(func)                 # 保留 __name__/__doc__/签名信息
    def wrapper(*args, **kwargs):
        # 调用前
        result = func(*args, **kwargs)
        # 调用后
        return result
    return wrapper


@decorator
def work():
    ...
```

### 计时

```python
from time import perf_counter

def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (perf_counter() - start) * 1000
            print(f"{func.__name__}: {elapsed_ms:.2f} ms")
    return wrapper
```

### 参数化装饰器

```python
def retry(times: int, delay: float):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except RuntimeError as exc:
                    last = exc
                    if attempt < times:
                        time.sleep(delay)
            raise last
        return wrapper
    return decorator


@retry(times=3, delay=0.1)
def flaky(): ...
```

记忆：

```text
retry(times=3)  -> decorator
decorator(func) -> wrapper
wrapper(...)    -> 执行
```

### 顺序

```python
@timed
@log_calls
def work(): ...

# 等价于 timed(log_calls(work))
# 调用：timed.wrapper -> log_calls.wrapper -> work
```

`@classmethod` / `@staticmethod` 通常放最外层（最上面）：

```python
class Demo:
    @classmethod
    @timed
    def create(cls): ...
```

### 坑

- 不用 `@wraps`：函数名变 `wrapper`，docstring 丢失。
- 装饰器里吞异常：调用方以为成功。
- 同步装饰器直接包 async 函数：计时的是“创建协程”，不是执行。
- 参数化装饰器写成两层：`@retry(3)` 会把 3 当函数。

---

## 上下文管理器

### 类实现

```python
class Timer:
    def __enter__(self):
        self.start = perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        elapsed_ms = (perf_counter() - self.start) * 1000
        print(f"{elapsed_ms:.2f} ms")
        # False/None：异常继续传播
        # True：吞掉异常（慎用）
        return False


with Timer() as timer:
    work()
```

### `@contextmanager`

```python
from contextlib import contextmanager

@contextmanager
def section(name: str):
    print(f"start {name}")
    try:
        yield                 # yield 之前 = __enter__
    finally:                  # yield 之后 = __exit__ 清理
        print(f"end {name}")


with section("load"):
    work()
```

### 原子写入

```python
@contextmanager
def atomic_write(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8") as file:
            yield file
        tmp.replace(path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
```

用法：

```python
with atomic_write(data_file) as file:
    json.dump(payload, file, ensure_ascii=False, indent=2)
```

### `__exit__` 返回值

| 返回值 | 行为 |
|---|---|
| `False` / `None` | 异常继续向外抛 |
| `True` | 吞掉异常，`with` 后面的代码继续 |

### 常用工具

```python
from contextlib import suppress

# 只忽略指定异常
with suppress(FileNotFoundError):
    Path("x").unlink()
```

### 坑

- `@contextmanager` 必须恰好 `yield` 一次。
- `__enter__` 抛异常时，`__exit__` 不会执行。
- `atomic_write` 不保证断电持久化；需要 `fsync`/目录同步。
- 临时文件和目标文件必须在同一文件系统，`replace` 才是原子的。
