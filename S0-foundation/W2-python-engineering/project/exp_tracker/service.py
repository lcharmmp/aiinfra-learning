"""
exp_tracker.service
===================

W2 的业务层：
- 用 Protocol 描述 store 需要哪些方法（结构化子类型）
- 全部方法加类型标注
- 用 @timed 装饰器记录关键操作耗时
- summary 返回 frozen dataclass，而不是裸 dict

Protocol 的好处：
- service 不依赖 JsonExperimentStore 的具体实现，只依赖接口。
- 测试时可以传一个假 store，不需要真的读写 JSON。
- mypy 能检查“传进来的对象有没有这些方法”。
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from typing import Protocol

from .models import Experiment, Summary
from .utils.decorators import timed

logger = logging.getLogger(__name__)


class ExperimentStore(Protocol):
    """store 需要提供的最小接口。"""

    def add(self, experiment: Experiment) -> Experiment: ...

    def list_all(self) -> list[Experiment]: ...

    def iter_all(self) -> Iterator[Experiment]: ...

    def find_by_id(self, experiment_id: str) -> Experiment: ...

    def delete(self, experiment_id: str) -> Experiment: ...


class ExperimentService:
    """实验记录的业务用例。"""

    def __init__(self, store: ExperimentStore) -> None:
        """保存 store 引用；依赖注入，方便测试。"""
        self.store = store

    @timed
    def add_experiment(
        self,
        name: str,
        model: str,
        learning_rate: float,
        batch_size: int,
        accuracy: float,
        loss: float,
        notes: str = "",
    ) -> Experiment:
        """创建并保存一条实验记录。"""

        # 校验在 Experiment.__post_init__ 里完成
        experiment = Experiment(
            name=name,
            model=model,
            learning_rate=learning_rate,
            batch_size=batch_size,
            accuracy=accuracy,
            loss=loss,
            notes=notes,
        )

        saved = self.store.add(experiment)
        logger.info("added experiment %s", saved.experiment_id)
        return saved

    def list_experiments(self) -> list[Experiment]:
        """返回所有实验记录。"""
        return self.store.list_all()

    def iter_experiments(self) -> Iterator[Experiment]:
        """逐条产出实验记录。

        返回生成器；调用方可以用 for 循环，也可以 next()。
        """
        return self.store.iter_all()

    def find_experiment(self, experiment_id: str) -> Experiment:
        """按 ID 查找。"""
        return self.store.find_by_id(experiment_id)

    def delete_experiment(self, experiment_id: str) -> Experiment:
        """按 ID 删除，返回被删除的记录。"""
        deleted = self.store.delete(experiment_id)
        logger.info("deleted experiment %s", deleted.experiment_id)
        return deleted

    @timed
    def summary(self) -> Summary:
        """计算汇总统计，返回不可变的 Summary。"""

        experiments = self.store.list_all()

        if not experiments:
            return Summary(
                count=0,
                best_accuracy=None,
                best_experiment=None,
                average_loss=None,
                models=(),
            )

        # 准确率最高的实验
        best = max(experiments, key=lambda experiment: experiment.accuracy)

        # 平均 loss
        average_loss = sum(experiment.loss for experiment in experiments) / len(
            experiments
        )

        # 去重后排序，转成 tuple 保证 Summary 真正不可变
        models = tuple(sorted({experiment.model for experiment in experiments}))

        return Summary(
            count=len(experiments),
            best_accuracy=best.accuracy,
            best_experiment=best.name,
            average_loss=average_loss,
            models=models,
        )
