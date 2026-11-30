"""
exp_tracker.models
==================

W2 的数据模型：
- Experiment 改成 dataclass，减少 __init__/__repr__ 样板代码
- 全部字段加类型标注
- 用 field(default_factory=...) 处理可变默认值
- 用 __post_init__ 做运行时转换和校验
- 用 asdict 做序列化
- 额外用 frozen dataclass 表示 Summary

注意：类型标注不会在运行时强制类型。
例如 Experiment(name=123) 仍然能创建对象，除非你在 __post_init__ 里校验。
类型标注主要给 IDE、mypy、读代码的人看。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

from .errors import ValidationError


def _new_experiment_id() -> str:
    """生成 8 位十六进制实验 ID。

    uuid4().hex 是 32 位十六进制字符串；[:8] 取前 8 位。
    对学习项目足够唯一；生产环境建议用完整 UUID 或数据库自增 ID。
    """
    return uuid4().hex[:8]


def _now_iso() -> str:
    """返回本地时间的 ISO 8601 字符串。

    timespec="seconds" 表示精确到秒，例如 2026-11-23T09:00:00。
    """
    return datetime.now().isoformat(timespec="seconds")


@dataclass(eq=False)
class Experiment:
    """一条训练/评测实验记录。

    为什么 eq=False？
    - dataclass 默认的 __eq__ 比较所有字段。
    - 业务上“同一条实验”由 experiment_id 决定，改 accuracy 后仍是同一条。
    - 所以关掉自动生成的 __eq__，自己按 ID 实现。
    """

    # 必填字段：没有默认值，创建对象时必须提供
    name: str
    model: str
    learning_rate: float
    batch_size: int
    accuracy: float
    loss: float

    # 可选字段：有默认值，可以不传
    notes: str = ""

    # default_factory：每次创建实例时调用函数，得到独立的新值
    # 不要写 experiment_id: str = _new_experiment_id()
    # 那样所有实例会共享同一个 ID（默认值只在类定义时求值一次）
    experiment_id: str = field(default_factory=_new_experiment_id)
    created_at: str = field(default_factory=_now_iso)

    def __post_init__(self) -> None:
        """dataclass 生成 __init__ 后自动调用；适合做转换和校验。"""

        # 1. 数值字段转换：用户输入/JSON 可能是字符串
        try:
            self.learning_rate = float(self.learning_rate)
            self.batch_size = int(self.batch_size)
            self.accuracy = float(self.accuracy)
            self.loss = float(self.loss)
        except (TypeError, ValueError) as exc:
            # 包装成业务异常，并保留原始原因
            raise ValidationError(f"数值字段格式不正确: {exc}") from exc

        # 2. 字符串清洗：None 当空字符串，去掉首尾空白
        self.name = str(self.name).strip() if self.name is not None else ""
        self.model = str(self.model).strip() if self.model is not None else ""
        self.notes = str(self.notes).strip() if self.notes is not None else ""

        # 3. ID/时间也做一次字符串清洗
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

        # 4. 统一校验
        self.validate()

    def validate(self) -> None:
        """检查业务不变量；不合法抛 ValidationError。"""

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
        """转成可 JSON 序列化的字典。

        asdict 会递归把 dataclass 转成 dict；这里字段都是基本类型，
        所以结果可以直接 json.dumps。
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Experiment:
        """从字典创建 Experiment；用于读取 JSON。

        必填字段缺失时一次性列出所有缺失项，而不是只报第一个。
        """

        if not isinstance(data, dict):
            raise ValidationError("实验记录必须是字典")

        required_fields = [
            "name",
            "model",
            "learning_rate",
            "batch_size",
            "accuracy",
            "loss",
        ]
        missing = [field_name for field_name in required_fields if field_name not in data]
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

    @property
    def is_successful(self) -> bool:
        """准确率 >= 0.9 视为成功。"""
        return self.accuracy >= 0.9

    def summary(self) -> str:
        """一行终端摘要。"""
        return (
            f"[{self.experiment_id}] {self.name} | "
            f"model={self.model} | acc={self.accuracy:.3f} | "
            f"loss={self.loss:.3f} | lr={self.learning_rate:g} | "
            f"bs={self.batch_size}"
        )

    def __eq__(self, other: object) -> bool:
        """按 experiment_id 判断是否是同一条记录。"""
        if not isinstance(other, Experiment):
            return NotImplemented
        return self.experiment_id == other.experiment_id

    def __str__(self) -> str:
        """print(exp) 时使用摘要，而不是 dataclass 的长 repr。"""
        return self.summary()


@dataclass(frozen=True)
class Summary:
    """汇总统计结果。

    frozen=True：创建后不能修改字段，适合“查询结果”这种值对象。
    注意：frozen 只阻止属性重新赋值，不会深度冻结 list/dict；
    所以 models 用 tuple 而不是 list，保证真正不可变。
    """

    count: int
    best_accuracy: float | None
    best_experiment: str | None
    average_loss: float | None
    models: tuple[str, ...]
