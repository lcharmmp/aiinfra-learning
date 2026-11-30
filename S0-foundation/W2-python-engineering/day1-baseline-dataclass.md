# Day 1 · 基线检查 + dataclass 重构

> 阶段：S0 地基期 · W2 第 1 天
> 日期：2026-11-23（周一）
> 今日交付：W1 遗留问题修好；`Experiment` 改成 dataclass；`Summary` 用 frozen dataclass；测试全绿

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:20 | 跑 W1 测试，定位两个遗留问题 | 基线问题清单 |
| 0:20 - 0:40 | 修测试导入 + `best.id` | 测试恢复 |
| 0:40 - 1:30 | dataclass 基础 + 跑示例 | 理解自动生成的方法 |
| 1:30 - 2:40 | 改 `models.py`：Experiment/Summary | dataclass 版本 |
| 2:40 - 3:00 | 跑测试 + Git 提交 | 全绿 + commit |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

> W2 直接在 W1 的 `project/` 上重构。`W2-python-engineering/project/` 是参考实现，卡住时对照，不要整目录复制。
> 如果你在 `my_project/` 里练习，把下面的 `W1.../project` 换成你的目录；修法和步骤完全一样。

---

## 1. 开周基线：先让 W1 项目跑绿

进入 W1 项目：

```bash
# cd：change directory，切换目录
cd /root/aiinfra/S0-foundation/W1-environment-and-python/project

# python3 -m：把后面的模块当脚本运行（-m = module）
# unittest：Python 标准库测试框架
# discover：自动发现测试文件
# -s tests：start directory，从 tests/ 目录开始找 test_*.py
# -v：verbose，输出每个测试用例的名称和结果
python3 -m unittest discover -s tests -v
```

你应该看到两类错误（或至少其中一类）：

```text
ERROR: test_models (unittest.loader._FailedTest)
ImportError: attempted relative import with no known parent package

ERROR: test_summary (test_service.TestExperimentService)
AttributeError: 'Experiment' object has no attribute 'id'
```

这不是 W2 新内容，而是 W1 收尾时留下的两个问题。先修好，再重构，否则你会分不清“新改动坏了”还是“旧问题”。

---

## 2. 修复 1：测试文件的相对导入

打开 `tests/test_models.py`，如果看到：

```python
from ..exp_tracker.errors import ValidationError
from ..exp_tracker.models import Experiment
```

改成绝对导入：

```python
# 从 project/ 根目录运行测试时，project/ 在 sys.path 里
# exp_tracker 是顶层包，直接导入即可
from exp_tracker.errors import ValidationError
from exp_tracker.models import Experiment
```

为什么 `..` 会失败：

```text
project/
├── exp_tracker/          <- 包
└── tests/                <- 也是包
    └── test_models.py    <- 被 unittest discover 当作顶层模块加载
```

`..exp_tracker` 的意思是“tests 的父包里的 exp_tracker”。但 `project/` 本身没有 `__init__.py`，不是包；`tests` 没有父包，所以 `..` 找不到。

验证：

```bash
# 只跑 models 测试
# tests.test_models：模块路径（点号表示包路径）
# -v：verbose
python3 -m unittest tests.test_models -v
```

---

## 3. 修复 2：`best.id` 与 `experiment_id`

打开 `exp_tracker/service.py`，`summary()` 里：

```python
"best_experiment": best.id,
```

但 `Experiment` 的字段是 `experiment_id`，没有 `id`。改成：

```python
"best_experiment": best.experiment_id,
```

如果你确实想把字段统一改名为 `id`，那要同时改：

- `models.py` 的字段、`to_dict/from_dict`
- `storage.py` 的 `find_by_id/delete/add` 里的 ID 比较
- `service.py` 的 `find_experiment/delete_experiment`
- `cli.py` 的输入/输出
- 所有测试和 `data/experiments.json`

**W2 不建议中途改名**：重构的目标是“行为不变、结构变好”，不是顺便改协议。先用 `experiment_id` 保持一致。

修完再跑：

```bash
# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v
```

应该全绿。**先提交一次**，把“修旧问题”和“W2 新重构”分开：

```bash
# git add：把修改加入暂存区
# .：当前目录及子目录（会遵守 .gitignore）
git add .

# git commit：提交
# -m：提交说明
git commit -m "fix: repair W1 test import and summary field"
```

---

## 4. dataclass 基础

### 4.1 手写类 vs dataclass

W1 的 `Experiment`：

```python
class Experiment:
    def __init__(self, name, model, learning_rate, batch_size, accuracy, loss, ...):
        self.name = name
        self.model = model
        # ... 十几个赋值

    def __repr__(self):
        return f"Experiment(...)"

    def __eq__(self, other):
        ...
```

其中 `__init__`、`__repr__`、`__eq__` 大部分是样板代码。dataclass 自动生成：

```python
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int = 0

p = Point(1, 2)
print(p)              # Point(x=1, y=2) 自动 __repr__
print(p == Point(1, 2))  # True 自动 __eq__
```

### 4.2 `field(default_factory=...)`

默认值只在**类定义时**求值一次。可变对象/需要每次新值的字段必须用 `default_factory`：

```python
from dataclasses import dataclass, field

@dataclass
class Config:
    name: str
    # 错误：所有实例共享同一个列表
    # tags: list[str] = []

    # 正确：每次创建实例调用 list()，得到新列表
    tags: list[str] = field(default_factory=list)
```

`Experiment` 的 ID 也一样：

```python
# 错误：所有实例共享同一个 ID
# experiment_id: str = _new_experiment_id()

# 正确：每次创建实例调用函数
experiment_id: str = field(default_factory=_new_experiment_id)
```

### 4.3 `__post_init__`

dataclass 生成的 `__init__` 只负责赋值，不做校验。需要转换/校验时用 `__post_init__`：

```python
@dataclass
class Experiment:
    name: str
    accuracy: float

    def __post_init__(self) -> None:
        # 类型标注不会在运行时强制类型，这里手动转换/校验
        self.name = str(self.name).strip()
        self.accuracy = float(self.accuracy)

        if not self.name:
            raise ValueError("name 不能为空")
        if not 0 <= self.accuracy <= 1:
            raise ValueError("accuracy 必须在 0~1")
```

### 4.4 `frozen=True`

```python
@dataclass(frozen=True)
class Summary:
    count: int
    models: tuple[str, ...]
```

- 不能重新赋值 `summary.count = 3`，会抛 `FrozenInstanceError`。
- 不会深度冻结 list/dict；所以 `models` 用 tuple，保证真正不可变。

### 4.5 `asdict`

```python
from dataclasses import asdict

data = asdict(experiment)   # dataclass -> dict
```

比手写 `to_dict` 少样板代码；字段改名时自动同步。

### 4.6 跑今天的示例

```bash
# cd：进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 运行 dataclass 示例
python3 examples/day1_dataclass.py
```

示例覆盖：自动生成方法、`default_factory`、`__post_init__`、`frozen`、`asdict`、`eq=False`。

---

## 5. 改造 `models.py`

目标：把 W1 的普通 `Experiment` 改成 dataclass，并新增 `Summary`。

### 5.1 字段定义

```python
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

from .errors import ValidationError


def _new_experiment_id() -> str:
    # uuid4().hex 是 32 位十六进制；[:8] 取前 8 位
    return uuid4().hex[:8]


def _now_iso() -> str:
    # timespec="seconds"：精确到秒
    return datetime.now().isoformat(timespec="seconds")


@dataclass(eq=False)
class Experiment:
    # 必填字段
    name: str
    model: str
    learning_rate: float
    batch_size: int
    accuracy: float
    loss: float

    # 可选字段
    notes: str = ""

    # default_factory：每次创建实例调用函数，得到新 ID/时间
    experiment_id: str = field(default_factory=_new_experiment_id)
    created_at: str = field(default_factory=_now_iso)
```

注意：

- `from __future__ import annotations` 让标注延迟求值，可以写 `str | None` 等新语法，也让前向引用更安全。
- `eq=False`：关掉 dataclass 自动生成的“比较所有字段”，自己按 ID 实现。
- 字段顺序：必填字段在前，有默认值的字段在后；否则 dataclass 会报 `non-default argument follows default argument`。

### 5.2 `__post_init__`

```python
    def __post_init__(self) -> None:
        try:
            self.learning_rate = float(self.learning_rate)
            self.batch_size = int(self.batch_size)
            self.accuracy = float(self.accuracy)
            self.loss = float(self.loss)
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"数值字段格式不正确: {exc}") from exc

        # 注意：str(None) 会变成 "None"，所以先判断 is not None
        self.name = str(self.name).strip() if self.name is not None else ""
        self.model = str(self.model).strip() if self.model is not None else ""
        self.notes = str(self.notes).strip() if self.notes is not None else ""

        self.experiment_id = (
            str(self.experiment_id).strip()
            if self.experiment_id
            else _new_experiment_id()
        )
        self.created_at = (
            str(self.created_at).strip()
            if self.created_at
            else _now_iso()
        )

        self.validate()
```

### 5.3 `validate` / `to_dict` / `from_dict`

```python
    def validate(self) -> None:
        if not self.name:
            raise ValidationError("实验名 name 不能为空")
        if len(self.name) > 50:
            raise ValidationError("实验名 name 不能超过 50 个字符")
        if not self.model:
            raise ValidationError("模型名 model 不能为空")
        if self.learning_rate <= 0:
            raise ValidationError("learning_rate 必须大于 0")
        if self.batch_size <= 0:
            raise ValidationError("batch_size 必须大于 0")
        if not 0 <= self.accuracy <= 1:
            raise ValidationError("accuracy 必须在 0 到 1 之间")
        if self.loss < 0:
            raise ValidationError("loss 不能为负数")
        if len(self.notes) > 500:
            raise ValidationError("notes 不能超过 500 个字符")

    def to_dict(self) -> dict[str, Any]:
        # asdict 递归转 dict；字段都是基本类型，可直接 json.dumps
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Experiment:
        if not isinstance(data, dict):
            raise ValidationError("实验记录必须是字典")

        required = ["name", "model", "learning_rate", "batch_size", "accuracy", "loss"]
        missing = [key for key in required if key not in data]
        if missing:
            raise ValidationError(f"实验记录缺少字段: {', '.join(missing)}")

        return cls(
            name=data["name"],
            model=data["model"],
            learning_rate=data["learning_rate"],
            batch_size=data["batch_size"],
            accuracy=data["accuracy"],
            loss=data["loss"],
            notes=data.get("notes", ""),
            experiment_id=data.get("experiment_id") or _new_experiment_id(),
            created_at=data.get("created_at") or _now_iso(),
        )
```

### 5.4 `__eq__` 与 `__str__`

```python
    def __eq__(self, other: object) -> bool:
        # 业务身份由 experiment_id 决定
        if not isinstance(other, Experiment):
            return NotImplemented
        return self.experiment_id == other.experiment_id

    def __str__(self) -> str:
        # print(exp) 用摘要，而不是 dataclass 的长 repr
        return self.summary()
```

### 5.5 `Summary`

```python
@dataclass(frozen=True)
class Summary:
    count: int
    best_accuracy: float | None
    best_experiment: str | None
    average_loss: float | None
    models: tuple[str, ...]
```

`service.summary()` 返回 `Summary` 对象，而不是 dict：

```python
return Summary(
    count=len(experiments),
    best_accuracy=best.accuracy,
    best_experiment=best.name,
    average_loss=average_loss,
    models=tuple(sorted({experiment.model for experiment in experiments})),
)
```

CLI 里用属性访问：`summary.count`、`summary.best_accuracy`；测试也这样断言。

---

## 6. 跑测试与提交

```bash
# 回到 W1 项目（或者你正在重构的目录）
cd /root/aiinfra/S0-foundation/W1-environment-and-python/project

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v
```

如果还有测试断言 dict 风格（`summary["count"]`），改成属性风格（`summary.count`）。改完后：

```bash
# git add：暂存改动
git add exp_tracker/models.py exp_tracker/service.py tests/

# git commit：提交
# -m：提交说明
git commit -m "refactor: convert Experiment and Summary to dataclasses"
```

---

## 7. 明日预告

Day 2 进入类型标注：

- `list[str]`、`dict[str, Any]`、`X | None`
- `TypeAlias`、`Callable`、`Protocol`
- `from __future__ import annotations`
- mypy 的安装与运行
- 把 storage/service/cli 的签名补全

---

## 8. 复盘问答

> 这些问题来自今天的基线修复和 dataclass 重构。先自己答，再看解析。

### Q1. dataclass 自动生成了什么？为什么还要 `__post_init__`？

`@dataclass` 根据字段声明自动生成：

- `__init__`：按字段顺序接收参数
- `__repr__`：`Experiment(name='x', accuracy=0.9, ...)`
- `__eq__`：默认比较所有字段（除非 `eq=False`）

它不生成：

- 类型转换（`"0.9"` -> `0.9`）
- 业务校验（accuracy 范围、空名字）
- 自定义 `__eq__`（按 ID 比较）
- 序列化（`to_dict/from_dict`，但可以用 `asdict`）

这些放在 `__post_init__` / 自定义方法里。dataclass 只减少样板代码，不替你保证业务正确。

### Q2. `field(default_factory=...)` 和普通默认值有什么区别？

普通默认值在**类定义时**求值一次：

```python
# 所有实例共享同一个列表
class Bad:
    items = []
```

dataclass 里同理：

```python
# 所有实例共享同一个 ID
experiment_id: str = _new_experiment_id()
```

`default_factory` 在**每次创建实例时**调用：

```python
# 每次创建实例生成新 ID
experiment_id: str = field(default_factory=_new_experiment_id)
```

规则：

- 不可变值（int/str/tuple/None）可以直接写默认值。
- 可变对象（list/dict/set）或需要每次新值的字段，用 `default_factory`。

### Q3. `eq=False` 后为什么还要自己写 `__eq__`？dataclass 默认 `__eq__` 有什么问题？

dataclass 默认 `__eq__` 比较所有字段。对 `Experiment` 来说，这不符合业务语义：

- 同一条实验修改了 accuracy 后，仍然是同一条记录。
- 测试里 `assertEqual(exp, restored)` 会因为浮点/时间字段差异失败。

所以用 `@dataclass(eq=False)` 关掉自动生成的 `__eq__`，自己按 `experiment_id` 比较：

```python
def __eq__(self, other: object) -> bool:
    if not isinstance(other, Experiment):
        return NotImplemented
    return self.experiment_id == other.experiment_id
```

如果你更希望保留 dataclass 默认 eq，也可以把所有字段设为 `compare=False`，只让 ID 参与比较；但可读性不如显式 `__eq__`。

### Q4. `frozen=True` 能防止所有修改吗？`Summary` 为什么用 tuple？

`frozen=True` 只阻止**属性重新赋值**：

```python
summary.count = 3   # FrozenInstanceError
```

它不会深度冻结容器：

```python
@dataclass(frozen=True)
class BadSummary:
    models: list[str]

s = BadSummary(["a"])
s.models.append("b")   # 允许！list 本身可变
```

所以 `Summary.models` 用 `tuple[str, ...]`，真正不可变。这也让 `Summary` 更适合做缓存 key/跨线程共享。

### Q5. `asdict` 和手写 `to_dict` 怎么选？

- `asdict`：字段少、结构简单、字段名与 dataclass 一致时首选；自动同步字段改名。
- 手写 `to_dict`：需要改字段名、脱敏、格式化时间、排除字段时用。

W2 的 `Experiment.to_dict()` 用 `asdict`，因为 JSON 字段名和 dataclass 字段完全一致。如果以后要加 `schema_version` 或把 `created_at` 转成时间戳，就改成手写。

### Q6. `str(None)` 为什么变成 `"None"`？W1/W2 怎么处理？

```python
value = None
print(str(value))   # "None"
print(type(str(value)))  # <class 'str'>
```

`str(None)` 不会报错，而是返回字符串 `"None"`。如果直接写：

```python
self.name = str(name).strip()
```

那么 `name=None` 会变成 `"None"`，非空校验会通过，产生一条名字叫 `"None"` 的脏数据。

正确写法：

```python
self.name = str(name).strip() if name is not None else ""
```

先判断 `None`，再 `str()`。其他字符串字段（`model`、`notes`）同理。

### Q7. W1 测试文件的相对导入为什么失败？怎么修？

`from ..exp_tracker...` 需要包上下文。在 `project/` 下运行 `python3 -m unittest discover -s tests -v` 时，`tests` 是顶层包，没有父包，`..` 找不到。

修法（W2 推荐）：

```python
from exp_tracker.errors import ValidationError
from exp_tracker.models import Experiment
```

因为从 `project/` 运行，`project/` 在 `sys.path` 里，`exp_tracker` 是顶层包。

如果一定要相对导入，需要让 `project` 成为包，并从上一级运行：

```bash
# -s project/tests：从 project/tests 开始发现
# -t .：top-level directory 设为当前目录
python3 -m unittest discover -s project/tests -t . -v
```

W2 不推荐；测试导入方式要和项目运行方式一致。

### Q8. `best.id` 和 `best.experiment_id` 怎么选？

看当前模型的字段名。W1/W2 的 `Experiment` 字段是 `experiment_id`，所以用 `best.experiment_id`。

不要为了少打几个字符把字段改成 `id`：

- `id` 是内置函数名，做字段名可读性差。
- 改名要同步 `to_dict/from_dict`、storage、service、CLI、测试、JSON 数据，容易漏。
- W2 的目标是重构结构，不是改数据协议。

如果确实要改，单独开一个 commit，先改模型和序列化，再改所有引用，最后跑全量测试。
