"""
Day 4 示例：上下文管理器。

运行方式（在 W2 目录下）：

    python3 examples/day4_context_managers.py

覆盖：
- with 的进入/退出流程
- 类实现 __enter__ / __exit__
- contextlib.contextmanager 用生成器实现
- 异常是否会传播（__exit__ 返回 False）
- 原子写入 atomic_write
"""

from __future__ import annotations

import json
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, TextIO


# ----------------------------------------------------------------------
# 1. 类实现：计时器
# ----------------------------------------------------------------------
class Timer:
    """with Timer() as timer: ... 结束后打印耗时。"""

    def __enter__(self) -> "Timer":
        # 进入 with 时执行；返回值会赋给 as 后面的变量
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        """退出 with 时执行。

        参数：
        - exc_type：异常类型；没有异常时为 None
        - exc：异常实例
        - tb：traceback

        返回值：
        - False：不吞异常，异常继续向外传播
        - True：吞掉异常（除非你明确知道在做什么，否则不要返回 True）
        """
        elapsed_ms = (time.perf_counter() - self.start) * 1000
        print(f"  Timer: {elapsed_ms:.2f} ms")
        return False


print("1. 类实现上下文管理器")
with Timer():
    time.sleep(0.01)
print()


# ----------------------------------------------------------------------
# 2. contextmanager：用生成器写
# ----------------------------------------------------------------------
@contextmanager
def section(name: str) -> Iterator[None]:
    """在进入/退出时打印分隔线。"""
    print(f"  --- {name} start ---")
    try:
        # yield 之前的代码 = __enter__
        yield
        # yield 之后的代码 = 正常退出
    finally:
        # 无论是否异常都会执行 = 清理逻辑
        print(f"  --- {name} end ---")


print("2. contextmanager")
with section("load data"):
    print("  doing work...")
print()


# ----------------------------------------------------------------------
# 3. 异常传播：__exit__ 返回 False
# ----------------------------------------------------------------------
print("3. 异常传播")
try:
    with section("with error"):
        raise RuntimeError("boom")
except RuntimeError as exc:
    print("  捕获到异常:", exc)
print()


# ----------------------------------------------------------------------
# 4. 原子写入上下文管理器
# ----------------------------------------------------------------------
@contextmanager
def atomic_write(path: Path) -> Iterator[TextIO]:
    """写临时文件，正常结束后原子替换目标文件。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(path.name + ".tmp")

    try:
        with tmp_path.open("w", encoding="utf-8") as file:
            yield file
        tmp_path.replace(path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


print("4. atomic_write")
with tempfile.TemporaryDirectory() as tmp:
    data_file = Path(tmp) / "data" / "experiments.json"

    with atomic_write(data_file) as file:
        json.dump({"count": 2}, file, ensure_ascii=False, indent=2)

    print("  written:", data_file.read_text(encoding="utf-8").strip())
    print("  tmp exists:", data_file.with_name(data_file.name + ".tmp").exists())

    # 故意在 with 里抛异常，验证临时文件会被清理
    try:
        with atomic_write(data_file) as file:
            file.write("half-written")
            raise RuntimeError("simulate crash")
    except RuntimeError as exc:
        print("  exception:", exc)
    print("  tmp exists after failure:", data_file.with_name(data_file.name + ".tmp").exists())
    print("  original still valid:", data_file.read_text(encoding="utf-8").strip())

print()
print("5. 总结")
print("  with 保证清理逻辑一定执行；")
print("  __exit__ 返回 False 时异常继续传播；")
print("  原子写入用 tmp + replace，避免半成品文件。")
