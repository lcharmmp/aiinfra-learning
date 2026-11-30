# dataclass / 类型标注一页纸

---

## dataclass

```python
from dataclasses import asdict, dataclass, field

@dataclass
class Point:
    x: int
    y: int = 0       # 有默认值的字段放后面


@dataclass(eq=False)
class Experiment:
    name: str
    accuracy: float
    notes: str = ""
    # default_factory：每次创建实例调用函数，得到新值
    experiment_id: str = field(default_factory=lambda: "id")

    def __post_init__(self) -> None:
        # 类型标注不强制运行时类型；这里做转换/校验
        self.accuracy = float(self.accuracy)
        if not 0 <= self.accuracy <= 1:
            raise ValueError("accuracy 必须在 0~1")

    def __eq__(self, other: object) -> bool:
        # eq=False 后自己按业务 ID 比较
        if not isinstance(other, Experiment):
            return NotImplemented
        return self.experiment_id == other.experiment_id


@dataclass(frozen=True)
class Summary:
    count: int
    models: tuple[str, ...]   # tuple 真正不可变
```

### 常用选项

| 选项 | 含义 |
|---|---|
| `@dataclass` | 自动生成 `__init__/__repr__/__eq__` |
| `eq=False` | 不生成 `__eq__`，自己实现 |
| `frozen=True` | 禁止属性重新赋值；不深度冻结容器 |
| `order=True` | 生成 `< <= > >=` 比较（少用） |
| `slots=True` | 生成 `__slots__`，省内存（3.10+） |
| `field(default_factory=list)` | 每次创建实例得到新列表 |
| `field(compare=False)` | 该字段不参与自动 `__eq__` |
| `field(repr=False)` | 该字段不出现在 `__repr__` |
| `asdict(obj)` | dataclass -> dict（递归） |

### 常见坑

- 可变默认值必须用 `default_factory`，否则所有实例共享。
- 必填字段不能放在有默认值的字段后面。
- `frozen=True` 不冻结 list/dict 内部。
- `asdict` 会递归复制；大对象/循环引用要小心。

---

## 类型标注

```python
from __future__ import annotations

from collections.abc import Iterator
from typing import Any, Callable, Protocol, TypeAlias


def average(values: list[float]) -> float: ...
def count(rows: list[dict[str, Any]]) -> dict[str, int]: ...
def first_two(values: tuple[int, ...]) -> tuple[int, int]: ...
def find(name: str) -> float | None: ...

ExperimentId: TypeAlias = str

def apply(values: list[int], func: Callable[[int], int]) -> list[int]: ...


class Store(Protocol):
    def add(self, item: str) -> None: ...
    def list_all(self) -> list[str]: ...
    def iter_all(self) -> Iterator[str]: ...
```

### 速查

| 写法 | 含义 |
|---|---|
| `list[str]` | 字符串列表 |
| `dict[str, int]` | 键 str、值 int 的字典 |
| `tuple[int, ...]` | 任意长度 int 元组 |
| `X | None` | 可能是 X 或 None |
| `Callable[[int], str]` | 接收 int、返回 str 的函数 |
| `Any` | 放弃检查（少用） |
| `object` | 所有类型的父类，调用前要收窄 |
| `Protocol` | 结构化接口，隐式满足 |

### `Any` vs `object`

```python
def dump(value: Any) -> None:
    print(value)             # 什么都能做

def describe(value: object) -> str:
    if isinstance(value, str):
        return value.strip() # 先收窄
    return str(value)
```

---

## mypy

```bash
# 在项目目录创建/激活虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# -m pip：用当前 Python 的 pip 模块
python3 -m pip install mypy

# -m mypy：运行 mypy 模块；exp_tracker：检查的包
python3 -m mypy exp_tracker

# --strict：严格模式（先普通模式通过，再逐模块收紧）
python3 -m mypy exp_tracker --strict

# --ignore-missing-imports：第三方库没有类型信息时临时用
python3 -m mypy exp_tracker --ignore-missing-imports
```

常见报错：

| 报错 | 修法 |
|---|---|
| `Missing return statement` | 补 return 或改成 `None` |
| `Item "None" ... has no attribute` | 先判空 |
| `Incompatible return value type` | 转换/修正标注 |
| `Need type annotation` | 空容器显式标注 `x: dict[str, int] = {}` |

`# type: ignore` 只在明确误判/第三方缺类型时用，并写原因。
