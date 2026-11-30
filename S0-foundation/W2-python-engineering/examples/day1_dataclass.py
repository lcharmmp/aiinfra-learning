"""
Day 1 示例：dataclass 基础。

运行方式（在 W2 目录下）：

    python3 examples/day1_dataclass.py

覆盖：
- @dataclass 自动生成 __init__/__repr__/__eq__
- field(default_factory=...) 处理可变默认值
- __post_init__ 做转换和校验
- frozen=True 创建不可变值对象
- asdict 转字典
- eq=False 自己实现 __eq__
"""

from dataclasses import FrozenInstanceError, asdict, dataclass, field


# ----------------------------------------------------------------------
# 1. 最小 dataclass：自动生成 __init__/__repr__/__eq__
# ----------------------------------------------------------------------
@dataclass
class Point:
    # 字段顺序就是 __init__ 参数顺序
    x: int
    y: int = 0
    # def __str__(self):
    #     return f"s"


point = Point(1, 2)
print("1. 最小 dataclass")
print("  point =", point)                 # 自动生成的 __repr__
print("  point == Point(1, 2):", point == Point(1, 2))  # 自动生成的 __eq__
print()


# ----------------------------------------------------------------------
# 2. default_factory：每个实例独立的可变容器
# ----------------------------------------------------------------------
@dataclass
class ModelConfig:
    name: str
    # 错误写法：tags: list[str] = []  -> 所有实例共享同一个列表
    # 正确写法：default_factory=list -> 每次创建实例调用 list()
    tags: list[str] = field(default_factory=list)
    precision: str = "fp16"


a = ModelConfig("qwen")
b = ModelConfig("llama")
a.tags.append("7b")

print("2. default_factory")
print("  a.tags =", a.tags)
print("  b.tags =", b.tags)   # []，说明不是共享列表
print()


# ----------------------------------------------------------------------
# 3. __post_init__：运行时转换和校验
# ----------------------------------------------------------------------
@dataclass
class Experiment:
    name: str
    accuracy: float

    def __post_init__(self) -> None:
        # 类型标注不会在运行时强制类型；这里手动清洗/校验
        self.name = str(self.name).strip()
        self.accuracy = float(self.accuracy)

        if not self.name:
            raise ValueError("name 不能为空")
        if not 0 <= self.accuracy <= 1:
            raise ValueError("accuracy 必须在 0~1")


exp = Experiment("  qwen  ", "0.923")
print("3. __post_init__")
print("  name =", repr(exp.name))          # 'qwen'，已 strip
print("  accuracy =", exp.accuracy, type(exp.accuracy).__name__)  # float

try:
    Experiment("", 0.9)
except ValueError as exc:
    print("  空名字被拒绝:", exc)
print()


# ----------------------------------------------------------------------
# 4. frozen=True：不可变值对象
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Summary:
    count: int
    models: tuple[str, ...]


summary = Summary(2, ("Qwen2.5-7B", "Llama-3-8B"))
print("4. frozen=True")
print("  summary =", summary)

try:
    # frozen 只阻止属性重新赋值；tuple 本身也不可变
    summary.count = 3  # type: ignore[misc]
except FrozenInstanceError as exc:
    print("  修改被拒绝:", type(exc).__name__)
print()


# ----------------------------------------------------------------------
# 5. asdict：dataclass -> dict
# ----------------------------------------------------------------------
print("5. asdict")
print("  asdict(point) =", asdict(point))
print("  asdict(exp) =", asdict(exp))
print()


# ----------------------------------------------------------------------
# 6. eq=False：自己实现 __eq__
# ----------------------------------------------------------------------
@dataclass(eq=False)
class Record:
    record_id: str
    value: float

    def __eq__(self, other: object) -> bool:
        # 业务身份由 record_id 决定
        if not isinstance(other, Record):
            return NotImplemented
        return self.record_id == other.record_id


r1 = Record("id-1", 0.9)
r2 = Record("id-1", 0.8)
r3 = Record("id-2", 0.9)
print("6. eq=False")
print("  r1 == r2:", r1 == r2)   # True，ID 相同
print("  r1 == r3:", r1 == r3)   # False，ID 不同
print()


# ----------------------------------------------------------------------
# 7. 对比：手写类 vs dataclass
# ----------------------------------------------------------------------
print("7. 对比")
print("  dataclass 自动生成了 __init__ / __repr__ / __eq__；")
print("  你只需要写字段、默认值和 __post_init__ 校验。")
