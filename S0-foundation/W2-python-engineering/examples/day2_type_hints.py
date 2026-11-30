"""
Day 2 示例：类型标注。

运行方式（在 W2 目录下）：

    python3 examples/day2_type_hints.py

覆盖：
- 基本类型标注
- from __future__ import annotations
- list[str] / dict[str, Any] / tuple[int, ...]
- X | None
- TypeAlias
- Callable
- Protocol（结构化子类型）
- get_type_hints 运行时读标注
- 类型标注不会强制运行时类型
"""

from __future__ import annotations

from typing import Any, Callable, Protocol, TypeAlias, get_type_hints


# ----------------------------------------------------------------------
# 1. 基本标注
# ----------------------------------------------------------------------
def add(a: int, b: int) -> int:
    """a、b 是 int，返回值是 int。"""
    return a + b


def normalize_name(name: str) -> str:
    """字符串进出。"""
    return name.strip().lower()


print("1. 基本标注")
print("  add(1, 2) =", add(1, 2))
print("  normalize_name('  Qwen ') =", normalize_name("  Qwen "))
print()


# ----------------------------------------------------------------------
# 2. 容器类型
# ----------------------------------------------------------------------
def average(values: list[float]) -> float:
    """list[float] 表示“浮点数列表”。"""
    return sum(values) / len(values)


def count_models(experiments: list[dict[str, Any]]) -> dict[str, int]:
    """统计每个模型出现次数。"""
    counts: dict[str, int] = {}
    for experiment in experiments:
        model = str(experiment["model"])
        counts[model] = counts.get(model, 0) + 1
    return counts


def first_two(values: tuple[int, ...]) -> tuple[int, int]:
    """tuple[int, ...] 表示“任意长度的 int 元组”。"""
    return values[0], values[1]


print("2. 容器类型")
print("  average([0.8, 0.9, 1.0]) =", average([0.8, 0.9, 1.0]))
print(
    "  count_models(...) =",
    count_models(
        [
            {"model": "Qwen2.5-7B", "accuracy": 0.9},
            {"model": "Qwen2.5-7B", "accuracy": 0.8},
            {"model": "Llama-3-8B", "accuracy": 0.85},
        ]
    ),
)
print("  first_two((1, 2, 3)) =", first_two((1, 2, 3)))
print()


# ----------------------------------------------------------------------
# 3. X | None
# ----------------------------------------------------------------------
def find_accuracy(records: list[dict[str, Any]], name: str) -> float | None:
    """找不到时返回 None，所以返回类型是 float | None。"""
    for record in records:
        if record["name"] == name:
            return float(record["accuracy"])
    return None


records = [{"name": "a", "accuracy": 0.9}]
print("3. X | None")
print("  find_accuracy(records, 'a') =", find_accuracy(records, "a"))
print("  find_accuracy(records, 'b') =", find_accuracy(records, "b"))
print()


# ----------------------------------------------------------------------
# 4. TypeAlias
# ----------------------------------------------------------------------
ExperimentId: TypeAlias = str


def load_experiment(experiment_id: ExperimentId) -> dict[str, Any]:
    """ExperimentId 只是 str 的别名，但读代码时语义更清楚。"""
    return {"experiment_id": experiment_id, "name": "demo"}


print("4. TypeAlias")
print("  load_experiment('abc') =", load_experiment("abc"))
print()


# ----------------------------------------------------------------------
# 5. Callable
# ----------------------------------------------------------------------
def apply(values: list[int], func: Callable[[int], int]) -> list[int]:
    """func 接收一个 int，返回一个 int。"""
    return [func(value) for value in values]


print("5. Callable")
print("  apply([1, 2, 3], lambda x: x * 2) =", apply([1, 2, 3], lambda x: x * 2))
print()


# ----------------------------------------------------------------------
# 6. Protocol：只依赖接口，不依赖具体类
# ----------------------------------------------------------------------
class Store(Protocol):
    """任何提供 add/list_all 的对象都可以当 Store。"""

    def add(self, item: str) -> None: ...

    def list_all(self) -> list[str]: ...


class MemoryStore:
    """一个最小实现，用于演示 Protocol。"""

    def __init__(self) -> None:
        self._items: list[str] = []

    def add(self, item: str) -> None:
        self._items.append(item)

    def list_all(self) -> list[str]:
        return list(self._items)


def add_items(store: Store, items: list[str]) -> int:
    """参数类型是 Protocol，不关心具体实现。"""
    for item in items:
        store.add(item)
    return len(store.list_all())


memory = MemoryStore()
print("6. Protocol")
print("  add_items(memory, ['a', 'b']) =", add_items(memory, ["a", "b"]))
print("  memory.list_all() =", memory.list_all())
print()


# ----------------------------------------------------------------------
# 7. get_type_hints：运行时读取标注
# ----------------------------------------------------------------------
print("7. get_type_hints")
print("  add hints =", get_type_hints(add))
print("  find_accuracy hints =", get_type_hints(find_accuracy))
print()


# ----------------------------------------------------------------------
# 8. 类型标注不会强制运行时类型
# ----------------------------------------------------------------------
print("8. 运行时不会强制类型")
print("  add('1', '2') =", add("1", "2"))  # 类型检查器会报错，但运行时仍执行
print("  说明：类型标注主要给 IDE/mypy 和读代码的人看；")
print("  运行时校验要在 __post_init__/validate 里自己做。")
