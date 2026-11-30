#原：from datetime import datetime
from __future__ import annotations
import datetime
from typing import Any
from .errors import ValidationError
from uuid import uuid4
from dataclasses import dataclass,field,asdict


def _new_experiment_id() -> str:
    return uuid4().hex[:8]

def _now_iso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")

@dataclass(eq=False)
class Experiment:
    name :str
    model :str
    learning_rate :float
    batch_size :int
    accuracy :float
    loss :float
    notes :str =''
    experiment_id :str = field(default_factory=_new_experiment_id)
    created_at :str = field(default_factory=_now_iso)

    def __post_init__(self) -> None:
        self.name = str(self.name).strip() if self.name is not None else ''
        self.model = str(self.model).strip() if self.model is not None else ''
        self.notes = str(self.notes).strip() if self.notes is not None else ''

        try:
            self.learning_rate = float(self.learning_rate)
            self.batch_size = int(self.batch_size)
            self.accuracy = float(self.accuracy)
            self.loss = float(self.loss)
        except (TypeError, ValueError) as exc:
            raise ValidationError(f'初始化时int/float错误：{exc}') from exc
        #必要，因为id和at可能是显示传的
        self.experiment_id = (
            str(self.experiment_id).strip() if self.experiment_id else _new_experiment_id()
        )
        self.created_at = (
            str(self.created_at).strip() if self.created_at else _now_iso()
        )

        self.validate()

    def validate(self) -> None:
        #没写长度限制
        if not self.name:
            raise ValidationError("name needed")
        if not self.model:
            raise ValidationError("model needed")
        if self.learning_rate <= 0:
            raise ValidationError("learning rate needed to be greater than 0")
        if self.batch_size <= 0:
            raise ValidationError("batch size needed to be greater than 0")
        if not 0 <= self.accuracy <= 1:
            raise ValidationError("accuracy needs to be between 0 and 1")
        if self.loss <= 0:
            raise ValidationError("loss needs to be greater than 0")

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Experiment:
        if not isinstance(data, dict):
            raise ValidationError("dict needed")
        required_keys = ["name", "model", "learning_rate", "batch_size", "accuracy", "loss", "notes", "experiment_id"]
        missing_keys = [key for key in required_keys if data.get(key) is None]
        if missing_keys:
            raise ValidationError(f"missing required keys: {missing_keys}")
        return cls(
            name=data["name"],
            model=data["model"],
            learning_rate=data["learning_rate"],
            batch_size=data["batch_size"],
            accuracy=data["accuracy"],
            loss=data["loss"],
            notes=data["notes"],
            experiment_id=data["experiment_id"],
            created_at=data["created_at"],
        )
    #property不加括号
    @property
    def is_successful(self) -> bool:
        if self.accuracy >=0.8:
            return True
        return False

    def summary(self) ->str:
        return (f"[{self.experiment_id}]name={self.name} model={self.model} "
                f"accuracy={self.accuracy:.3f} loss={self.loss:.3f} "
                f"notes={self.notes} created_at={self.created_at}")
    #没写repr

    def __eq__(self, other) -> bool:
        if not isinstance(other, Experiment):
            return NotImplemented
        return self.experiment_id == other.experiment_id

    def __str__(self) -> str:
        return self.summary()

@dataclass(frozen=True)
class Summary:
    count: int
    best_accuracy: float | None
    best_experiment: str | None
    average_loss: float | None
    models: tuple[str, ...]

