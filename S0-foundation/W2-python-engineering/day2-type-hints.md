# Day 2 · 类型标注 + mypy + Protocol

> 阶段：S0 地基期 · W2 第 2 天
> 日期：2026-11-24（周二）
> 今日交付：主要模块有类型标注；mypy 无 error（例外记录原因）

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾 dataclass 重构 | 口述昨天改了什么 |
| 0:15 - 1:10 | 类型标注基础 + 容器类型 + `X | None` | 跑通示例 |
| 1:10 - 1:40 | `TypeAlias` / `Callable` / `Protocol` | 理解结构化子类型 |
| 1:40 - 2:20 | 安装 mypy，给项目加标注 | mypy 第一次运行 |
| 2:20 - 2:50 | 修 mypy 报错 | 类型检查通过 |
| 2:50 - 3:00 | 跑测试 + 提交 | 全绿 + commit |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. 类型标注是什么

类型标注是写给**读代码的人、IDE、mypy** 看的契约：

```python
def add(a: int, b: int) -> int:
    return a + b
```

- `a: int`、`b: int`：参数类型
- `-> int`：返回值类型
- Python **运行时不会强制**这些类型；`add("1", "2")` 仍然会执行并返回 `"12"`。
- 类型检查器（mypy/pyright）会在运行前发现 `add("1", "2")` 的问题。

W2 的目标不是“为了标注而标注”，而是：

- 让函数签名自解释。
- 让 mypy 抓出“可能为 None”“返回类型不一致”等低级错误。
- 为后面读 vLLM/PyTorch 源码打基础（大型项目大量使用类型标注）。

---

## 2. 基本语法

```python
# 变量标注
name: str = "qwen"
count: int = 3
ratio: float = 0.9

# 函数标注
def normalize(text: str) -> str:
    return text.strip().lower()

# 没有返回值
def log(message: str) -> None:
    print(message)
```

容器类型（Python 3.9+ 可以直接用内置泛型）：

```python
# list[元素类型]
def average(values: list[float]) -> float:
    return sum(values) / len(values)

# dict[键类型, 值类型]
def count_models(rows: list[dict[str, object]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        model = str(row["model"])
        counts[model] = counts.get(model, 0) + 1
    return counts

# tuple[元素类型, ...]：任意长度、元素类型相同
def first_two(values: tuple[int, ...]) -> tuple[int, int]:
    return values[0], values[1]
```

`X | None`：

```python
def find_accuracy(name: str) -> float | None:
    # 找不到返回 None；调用方必须先判空
    if name == "a":
        return 0.9
    return None
```

`Any` vs `object`：

- `Any`：放弃类型检查，什么都能赋值/调用；少用。
- `object`：所有类型的父类，但调用前必须收窄类型。

```python
from typing import Any

def dump(value: Any) -> None:
    # value 可以是任何类型；mypy 不检查它的属性
    print(value)

def describe(value: object) -> str:
    # object 不能直接调用 .strip()；必须先 isinstance 收窄
    if isinstance(value, str):
        return value.strip()
    return str(value)
```

---

## 3. `from __future__ import annotations`

在文件第一行（docstring 之后）写：

```python
from __future__ import annotations
```

作用：

- 所有标注延迟求值（不立即执行）。
- 可以写前向引用，例如类内部引用自己。
- 可以写 `str | None` 等新语法，即使运行在较老的 Python 3.x。
- 减少启动时的类型求值开销。

W2 项目每个模块都加这一行；这是现代 Python 项目的常见做法。

---

## 4. `TypeAlias` 和 `Callable`

```python
from typing import Callable, TypeAlias

# 给复杂类型起名字
ExperimentId: TypeAlias = str

# Callable[[参数类型...], 返回类型]
def apply(values: list[int], func: Callable[[int], int]) -> list[int]:
    return [func(value) for value in values]
```

`TypeAlias` 只是别名，运行时还是 `str`；好处是语义清晰、改类型时只改一处。

---

## 5. `Protocol`：结构化子类型

W1 的 service 直接依赖 `JsonExperimentStore`。W2 用 `Protocol` 描述“store 需要哪些方法”：

```python
from collections.abc import Iterator
from typing import Protocol

from .models import Experiment


class ExperimentStore(Protocol):
    def add(self, experiment: Experiment) -> Experiment: ...

    def list_all(self) -> list[Experiment]: ...

    def iter_all(self) -> Iterator[Experiment]: ...

    def find_by_id(self, experiment_id: str) -> Experiment: ...

    def delete(self, experiment_id: str) -> Experiment: ...
```

然后：

```python
class ExperimentService:
    def __init__(self, store: ExperimentStore) -> None:
        self.store = store
```

好处：

- service 不依赖具体 JSON 实现，测试可以传内存假 store。
- mypy 会检查传入对象是否有这些方法。
- 不需要继承/注册，只要“长得像”。

`Protocol` vs 抽象基类（ABC）：

- ABC 需要显式继承。
- Protocol 是结构化子类型，隐式满足；更适合解耦。

---

## 6. 安装并运行 mypy

在 W2 项目目录创建虚拟环境（如果还没建）：

```bash
# cd：进入 W2 参考项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# python3 -m：把模块当脚本运行（-m = module）
# venv：标准库虚拟环境模块
# .venv：虚拟环境目录名
python3 -m venv .venv

# source：在当前 shell 执行激活脚本
source .venv/bin/activate

# python3 -m pip：用当前 Python 的 pip 模块
# install mypy：安装 mypy
python3 -m pip install mypy
```

运行：

```bash
# python3 -m mypy：把 mypy 当模块运行
# exp_tracker：要检查的包
python3 -m mypy exp_tracker
```

严格模式（W2 先跑通普通模式，再尝试）：

```bash
# --strict：启用严格检查（更啰嗦，但能抓更多问题）
python3 -m mypy exp_tracker --strict
```

如果第三方库没有类型存根，可临时加：

```bash
# --ignore-missing-imports：忽略没有类型信息的第三方 import
python3 -m mypy exp_tracker --ignore-missing-imports
```

W2 项目只用标准库，通常不需要这个参数。

---

## 7. 给项目加标注的顺序

按依赖方向，从叶子往上层：

```text
models.py  ->  storage.py  ->  service.py  ->  cli.py
```

### 7.1 `models.py`

```python
@dataclass(eq=False)
class Experiment:
    name: str
    model: str
    learning_rate: float
    batch_size: int
    accuracy: float
    loss: float
    notes: str = ""
    experiment_id: str = field(default_factory=_new_experiment_id)
    created_at: str = field(default_factory=_now_iso)

    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Experiment: ...
    def summary(self) -> str: ...
```

### 7.2 `storage.py`

```python
class JsonExperimentStore:
    def __init__(self, data_file: str | Path) -> None: ...
    def add(self, experiment: Experiment) -> Experiment: ...
    def list_all(self) -> list[Experiment]: ...
    def iter_all(self) -> Iterator[Experiment]: ...
    def find_by_id(self, experiment_id: str) -> Experiment: ...
    def delete(self, experiment_id: str) -> Experiment: ...
    def count(self) -> int: ...
```

### 7.3 `service.py`

```python
class ExperimentService:
    def __init__(self, store: ExperimentStore) -> None: ...
    def add_experiment(
        self,
        name: str,
        model: str,
        learning_rate: float,
        batch_size: int,
        accuracy: float,
        loss: float,
        notes: str = "",
    ) -> Experiment: ...
    def summary(self) -> Summary: ...
```

### 7.4 `cli.py`

```python
def build_parser() -> argparse.ArgumentParser: ...
def main(argv: list[str] | None = None) -> int: ...
```

---

## 8. 常见 mypy 报错

| 报错 | 原因 | 修法 |
|---|---|---|
| `Missing return statement` | 标注了返回类型但函数可能没 return | 补 return，或返回类型改成 `None` |
| `Incompatible return value type` | 返回值类型不匹配 | 转换/校验，或修正标注 |
| `Item "None" of "float | None" has no attribute` | 没判空 | `if x is None: ...` 或 `assert x is not None` |
| `Argument 1 has incompatible type` | 参数类型不匹配 | 转换类型或修正调用 |
| `Need type annotation for "counts"` | 空容器无法推断 | `counts: dict[str, int] = {}` |
| `Cannot find implementation or library stub` | 第三方库没类型信息 | `--ignore-missing-imports` 或安装 `types-*` |

`# type: ignore` 的使用：

```python
summary.count = 3  # type: ignore[misc]
```

只在“我明确知道这里类型系统误判”时用，并写清原因；不要用 `ignore` 掩盖真问题。

---

## 9. 跑示例

```bash
# cd：进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 运行类型标注示例
python3 examples/day2_type_hints.py
```

示例覆盖：基本标注、容器、`X | None`、`TypeAlias`、`Callable`、`Protocol`、`get_type_hints`，以及“运行时不会强制类型”。

---

## 10. 跑测试与提交

```bash
# 回到项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v

# 类型检查
# -m mypy：运行 mypy 模块；exp_tracker：检查这个包
python3 -m mypy exp_tracker
```

提交：

```bash
# git add：暂存改动
git add exp_tracker tests

# git commit：提交
# -m：提交说明
git commit -m "chore: add type annotations and Protocol to core modules"
```

---

## 11. 明日预告

Day 3 装饰器：

- `functools.wraps`
- `timed` / `log_calls`
- 参数化装饰器 `retry`
- 装饰器叠加顺序
- 把 `@timed` 用到 service 方法上

---

## 12. 复盘问答

> 这些问题来自类型标注和 mypy。先自己答，再看解析。

### Q1. 类型标注在运行时到底有什么用？

运行时几乎没用：Python 不会因为 `a: int` 就拒绝字符串。它主要给：

- IDE 补全/跳转
- mypy/pyright 静态检查
- 读代码的人
- 框架（FastAPI/Pydantic/dataclasses）做运行时反射

所以“运行时校验”仍然要自己写（`__post_init__`/`validate`）。

### Q2. `Any` 和 `object` 怎么选？

- `Any`：放弃检查，什么都能做；方便但危险，尽量少用。
- `object`：所有类型都能传，但调用前必须收窄；更安全。

```python
def dump(value: Any) -> None:
    print(value)          # 随便用

def describe(value: object) -> str:
    if isinstance(value, str):
        return value.strip()
    return str(value)
```

### Q3. `Optional[float]` 和 `float | None` 有什么区别？

语义完全一样；`float | None` 是新语法（Python 3.10+，配合 `from __future__ import annotations` 可在旧版本写）。W2 统一用 `| None`，更短。

### Q4. `Protocol` 和抽象基类（ABC）怎么选？

- ABC：需要显式继承，适合“有共享实现”的类层次。
- Protocol：结构化子类型，只要方法签名匹配就满足，适合解耦接口。

W2 的 store 用 Protocol：service 不需要知道具体实现，测试传假对象也能过 mypy。

### Q5. 为什么 `from __future__ import annotations` 能让旧版本也写 `X | None`？

它让所有标注延迟求值（以字符串形式保存），不在运行时执行 `X | None` 的表达式。因此语法层面的新写法不会在旧解释器上立即报错；但真正使用 `X | None` 的新语法仍然需要 Python 3.10+ 解析器。W2 运行在 3.10.12，没问题。

### Q6. mypy 报 `Missing return statement`，但我明明有 return？

常见原因：

- 分支没有覆盖所有路径（例如 `if` 有 return，`else` 没有）。
- 返回类型是 `int`，但某个分支返回 `None`。
- 函数末尾缺少 `return`。

修法：补全分支，或把返回类型改成 `int | None`，并让调用方判空。

### Q7. `--strict` 报太多，要不要一开始就开？

不要。顺序：

1. 先让普通模式 `python3 -m mypy exp_tracker` 通过。
2. 逐模块加 `--strict`，修一类问题。
3. 如果项目依赖第三方无类型库，用 `--ignore-missing-imports` 或 `types-*`。

`--strict` 是目标，不是起点。W2 的出口标准是“无 error”，不是“立刻 strict 全绿”。

### Q8. `# type: ignore` 可以用吗？

可以，但要有理由：

- 类型系统误判，且你确认运行时安全。
- 第三方库缺类型信息。
- 临时过渡，后面要移除。

不要用 `# type: ignore` 掩盖“可能为 None 没判空”这类真问题。每条 ignore 最好带错误码和原因：

```python
value = legacy_api()  # type: ignore[no-any-return]  # 第三方库无类型
```
