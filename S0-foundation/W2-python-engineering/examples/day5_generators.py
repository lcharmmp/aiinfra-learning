"""
Day 5 示例：迭代器与生成器。

运行方式（在 W2 目录下）：

    python3 examples/day5_generators.py

覆盖：
- 生成器函数 yield
- next() 与 StopIteration
- 生成器表达式
- itertools.islice
- yield from
- JSONL 流式读取
- 生成器流水线：filter -> map
- 内存占用对比（列表 vs 生成器）
"""

from __future__ import annotations

import json
import sys
import tempfile
from collections.abc import Iterable, Iterator
from itertools import islice
from pathlib import Path
from typing import Any


# ----------------------------------------------------------------------
# 1. 生成器函数
# ----------------------------------------------------------------------
def count_up_to(limit: int) -> Iterator[int]:
    """每次 yield 一个数；函数状态自动保存。"""
    current = 0
    while current < limit:
        yield current
        current += 1


print("1. 生成器函数")
numbers = count_up_to(3)
print("  next:", next(numbers))   # 0
print("  next:", next(numbers))   # 1
print("  next:", next(numbers))   # 2

try:
    next(numbers)
except StopIteration:
    print("  迭代结束：StopIteration")
print()


# ----------------------------------------------------------------------
# 2. 生成器表达式
# ----------------------------------------------------------------------
squares = (x * x for x in range(5))
print("2. 生成器表达式")
print("  类型:", type(squares).__name__)
print("  前三个:", list(islice(squares, 3)))  # islice 取前 3 个
print()


# ----------------------------------------------------------------------
# 3. yield from
# ----------------------------------------------------------------------
def chain(*iterables: Iterable[int]) -> Iterator[int]:
    """把多个可迭代对象串起来。"""
    for iterable in iterables:
        # yield from：把子迭代器的元素逐个 yield 出去
        yield from iterable


print("3. yield from")
print("  list(chain([1, 2], [3, 4])) =", list(chain([1, 2], [3, 4])))
print()


# ----------------------------------------------------------------------
# 4. JSONL 流式读取
# ----------------------------------------------------------------------
def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    """每行一个 JSON 对象。"""
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    """逐行读取 JSONL；一次只在内存里保留一行。"""
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def high_accuracy(records: Iterable[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    """过滤：只保留 accuracy >= 0.9 的记录。"""
    for record in records:
        if record["accuracy"] >= 0.9:
            yield record


def model_names(records: Iterable[dict[str, Any]]) -> Iterator[str]:
    """映射：只取 model 字段。"""
    for record in records:
        yield str(record["model"])


print("4. JSONL 流式读取 + 流水线")
with tempfile.TemporaryDirectory() as tmp:
    jsonl_path = Path(tmp) / "experiments.jsonl"
    write_jsonl(
        jsonl_path,
        [
            {"name": "a", "model": "Qwen2.5-7B", "accuracy": 0.92},
            {"name": "b", "model": "Llama-3-8B", "accuracy": 0.88},
            {"name": "c", "model": "Qwen2.5-7B", "accuracy": 0.95},
        ],
    )

    pipeline = model_names(high_accuracy(iter_jsonl(jsonl_path)))
    print("  高准确率模型:", list(pipeline))
print()


# ----------------------------------------------------------------------
# 5. 内存占用对比
# ----------------------------------------------------------------------
print("5. 内存占用对比")
large_list = [x for x in range(100_000)]
large_gen = (x for x in range(100_000))

# getsizeof 只算容器本身，不算元素引用的全部内存；
# 但足以说明列表要保存全部元素，生成器只保存当前状态。
print("  list 大小:", sys.getsizeof(large_list), "bytes")
print("  generator 大小:", sys.getsizeof(large_gen), "bytes")
print("  注意：生成器只能用一次；用完需要重新创建。")
print()


# ----------------------------------------------------------------------
# 6. 生成器的“一次性”
# ----------------------------------------------------------------------
print("6. 生成器只能用一次")
gen = (x for x in range(3))
print("  first pass:", list(gen))
print("  second pass:", list(gen))  # 空列表
print()


# ----------------------------------------------------------------------
# 7. 什么时候用生成器
# ----------------------------------------------------------------------
print("7. 使用场景")
print("  - 读大文件/日志：逐行处理，不一次性读入内存。")
print("  - 数据流水线：过滤 -> 转换 -> 聚合。")
print("  - 无限序列：斐波那契、传感器数据。")
print("  - 不需要随机访问、不需要重复遍历的场景。")
