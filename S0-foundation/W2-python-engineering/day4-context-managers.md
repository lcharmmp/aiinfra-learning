# Day 4 · 上下文管理器

> 阶段：S0 地基期 · W2 第 4 天
> 日期：2026-11-26（周四）
> 今日交付：`utils/context.py` 的 `atomic_write`；storage 写入改为 `with atomic_write(...)`

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾装饰器 | 口述装饰器三步 |
| 0:15 - 0:50 | `with` 语义 + 类实现 `__enter__/__exit__` | 手写 Timer |
| 0:50 - 1:20 | `contextlib.contextmanager` | 生成器版上下文管理器 |
| 1:20 - 2:10 | `atomic_write` 设计与实现 | 原子写入上下文 |
| 2:10 - 2:40 | 重构 `storage._write_all` | storage 使用 atomic_write |
| 2:40 - 3:00 | 跑测试 + 提交 | 全绿 + commit |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. `with` 到底做了什么

```python
with open("file.txt", "r", encoding="utf-8") as file:
    text = file.read()
```

大致等价于：

```python
file = open("file.txt", "r", encoding="utf-8")
try:
    text = file.read()
finally:
    file.close()
```

`with` 保证**退出时一定执行清理**，即使中间抛异常。这就是上下文管理器的核心价值。

---

## 2. 类实现：`__enter__` / `__exit__`

```python
class Timer:
    def __enter__(self):
        # 进入 with 时执行；返回值赋给 as 后面的变量
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        # 退出 with 时执行
        elapsed_ms = (time.perf_counter() - self.start) * 1000
        print(f"elapsed: {elapsed_ms:.2f} ms")

        # 返回 False：不吞异常，异常继续传播
        # 返回 True：吞掉异常（除非明确需要，否则不要）
        return False


with Timer() as timer:
    time.sleep(0.01)
```

`__exit__` 的参数：

| 参数 | 含义 |
|---|---|
| `exc_type` | 异常类型；没有异常时为 `None` |
| `exc` | 异常实例；没有异常时为 `None` |
| `tb` | traceback；没有异常时为 `None` |

规则：

- `return False` / `return None`：异常继续向外抛。
- `return True`：异常被吞掉，`with` 之后的代码继续执行。**慎用**。
- `__exit__` 自己抛异常：会覆盖原异常（除非你明确知道在做什么）。

---

## 3. `contextlib.contextmanager`：用生成器写

```python
from contextlib import contextmanager


@contextmanager
def section(name: str):
    print(f"--- {name} start ---")
    try:
        # yield 之前 = __enter__
        yield
        # yield 之后 = 正常退出
    finally:
        # 清理逻辑：无论是否异常都执行
        print(f"--- {name} end ---")


with section("load data"):
    print("working...")
```

关键：

- `yield` 之前是“进入”逻辑。
- `yield` 之后是“正常退出”逻辑。
- `try/finally` 保证异常时也清理。
- `yield` 出来的值会赋给 `as` 变量；不返回值就写 `yield`。

`@contextmanager` 适合“逻辑短、不需要维护复杂状态”的场景；复杂状态/多次复用可以用类。

---

## 4. `atomic_write`：原子写入

### 4.1 为什么需要

直接覆盖写：

```text
打开正式文件 -> 写一半 -> 进程崩溃/断电 -> 文件损坏
```

临时文件 + 原子替换：

```text
写 .tmp -> 写完 -> replace 成正式文件
```

任何时刻，正式文件要么是旧的完整版本，要么是新的完整版本。

### 4.2 实现

```python
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, TextIO


@contextmanager
def atomic_write(path: Path) -> Iterator[TextIO]:
    # 确保父目录存在
    path.parent.mkdir(parents=True, exist_ok=True)

    # 临时文件与目标文件同目录，保证 replace 是同一文件系统内的原子操作
    tmp_path = path.with_name(path.name + ".tmp")

    try:
        # 打开临时文件；with 结束时自动关闭
        with tmp_path.open("w", encoding="utf-8") as file:
            yield file

        # 正常退出：原子替换
        tmp_path.replace(path)
    except Exception:
        # 失败：清理临时文件，重新抛异常
        tmp_path.unlink(missing_ok=True)
        raise
```

细节：

- `path.parent.mkdir(parents=True, exist_ok=True)`：父目录逐级创建；已存在不报错。
- `tmp_path.unlink(missing_ok=True)`：文件不存在也不报错（Python 3.8+）。
- `except Exception` 后 `raise`：不能吞异常；清理完继续抛。
- `tmp_path.replace(path)`：同一文件系统内原子替换；跨文件系统可能退化成复制。

### 4.3 storage 怎么用

W1 的 `_write_all`：

```python
payload = [experiment.to_dict() for experiment in experiments]
tmp_file = self.data_file.with_name(self.data_file.name + ".tmp")
tmp_file.write_text(json.dumps(payload, ...), encoding="utf-8")
tmp_file.replace(self.data_file)
```

W2：

```python
with atomic_write(self.data_file) as file:
    json.dump(payload, file, ensure_ascii=False, indent=2)
```

好处：

- 原子写入逻辑只在一处实现。
- storage 只关心“写什么”，不关心“怎么保证不写坏”。
- 以后要用 `fsync`/文件锁，只改 `atomic_write`。

---

## 5. 跑示例

```bash
# cd：进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 运行上下文管理器示例
python3 examples/day4_context_managers.py
```

示例覆盖：类实现 `Timer`、`@contextmanager`、异常传播、`atomic_write` 成功/失败清理。

---

## 6. 跑测试与提交

```bash
# 回到项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v
```

重点测试：

- `test_atomic_write_leaves_no_tmp_file`
- 写入失败时原文件仍然有效（示例里演示，项目可加测试）

提交：

```bash
# git add：暂存 utils 和 storage
git add exp_tracker/utils exp_tracker/storage.py

# git commit：提交
# -m：提交说明
git commit -m "refactor: use atomic_write context manager in storage"
```

---

## 7. 明日预告

Day 5 迭代器/生成器：

- `Iterable` / `Iterator`
- `iter` / `next` / `StopIteration`
- 生成器函数、生成器表达式、`yield from`
- JSONL 流式读取
- storage 的 `iter_all()` 和 CLI 的 `list`

---

## 8. 复盘问答

> 这些问题来自 `with`、`__exit__` 和原子写入。先自己答，再看解析。

### Q1. `__exit__` 返回 `True` 和 `False` 有什么区别？

- `False`/`None`：不吞异常，异常继续向外传播。
- `True`：吞掉异常，`with` 之后的代码继续执行。

```python
class Suppress:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return True   # 吞掉所有异常


with Suppress():
    raise RuntimeError("boom")

print("still here")   # 会执行
```

除非你明确要“忽略某类异常”，否则返回 `False`。吞异常会让调用方以为成功，是生产事故的常见来源。

### Q2. `try/finally` 和上下文管理器怎么选？

- 一次性、局部的清理：`try/finally` 足够。
- 可复用、需要封装资源生命周期：上下文管理器更好。

上下文管理器的优势：

- 把“进入/退出”逻辑封装起来，调用方只写 `with`。
- 可以复用、组合（多个 `with`）。
- 可以用 `@contextmanager` 写得很短。

### Q3. `@contextmanager` 的生成器只能 yield 一次吗？

是。`@contextmanager` 要求生成器**恰好 yield 一次**：

- 不 yield：报 `RuntimeError: generator didn't yield`。
- yield 两次：报 `RuntimeError: generator didn't stop`。

它不是一个通用生成器；它只是用 `yield` 把“进入/退出”分成两段。

### Q4. `atomic_write` 真的能防断电吗？

它防的是“写一半留下损坏文件”，不是“数据一定落盘”。严格持久化还需要：

- `file.flush()` + `os.fsync(file.fileno())`：把数据刷到磁盘。
- 对目录 `fsync`：保证替换操作持久化。
- 文件锁/事务：防并发写。

W2 的目标是理解“临时文件 + 原子替换”的模式；生产级持久化需要数据库/文件系统层面的保证。

### Q5. 多个 `with` 可以写在一起吗？

可以：

```python
with open("a", "r") as fa, open("b", "w") as fb:
    fb.write(fa.read())
```

退出顺序与进入顺序相反：先关闭 `fb`，再关闭 `fa`。也可以用 `contextlib.ExitStack` 动态管理多个资源（W2 不展开）。

### Q6. `contextlib.suppress` 是什么？

它是标准库的“忽略指定异常”上下文管理器：

```python
from contextlib import suppress

with suppress(FileNotFoundError):
    Path("not-exist.txt").unlink()
```

等价于：

```python
try:
    Path("not-exist.txt").unlink()
except FileNotFoundError:
    pass
```

只忽略你明确列出的异常类型；不要 `suppress(Exception)` 吞一切。

### Q7. 上下文管理器里抛异常，资源还会关闭吗？

会，只要你在 `__exit__` 或 `finally` 里写了清理逻辑。`with` 保证 `__exit__` 被调用；文件对象的 `__exit__` 会关闭文件。

但注意：

- 如果 `__enter__` 抛异常，`__exit__` 不会被调用。
- 如果 `__exit__` 自己抛异常，原异常可能被覆盖。

### Q8. 为什么 `storage._write_all` 里还要 `except OSError`？

`atomic_write` 可能抛 `OSError`（磁盘满、权限不足、replace 失败）。storage 的职责是把底层错误包装成 `StorageError`，让上层只认识业务异常。

```python
try:
    with atomic_write(self.data_file) as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)
except OSError as exc:
    raise StorageError(f"写入数据文件失败: {self.data_file}") from exc
```

`from exc` 保留原始原因，调试时能看到根因。
