"""
exp_tracker.storage
===================

W2 的存储层：
- 全部方法加类型标注
- 用 atomic_write 上下文管理器做原子写入
- 新增 iter_all() 生成器，逐条产出实验
- 用 logging 记录读写数量和错误上下文

注意：JSON 数组格式仍然需要先把整个文件读进内存。
iter_all() 是“逐条产出”，但不是“边读磁盘边解析”；
真正的流式读取需要 JSONL 或 ijson。Day 5 的示例会演示 JSONL。
"""

from __future__ import annotations

import json
import logging
from collections.abc import Iterable, Iterator
from pathlib import Path

from .errors import ExperimentNotFoundError, StorageError, ValidationError
from .models import Experiment
from .utils.context import atomic_write

# 每个模块用自己的 logger；不要用 print 记录内部状态
logger = logging.getLogger(__name__)


class JsonExperimentStore:
    """基于 JSON 文件的实验存储。"""

    def __init__(self, data_file: str | Path) -> None:
        """初始化存储。

        参数
        ----
        data_file : str | Path
            JSON 文件路径；父目录不存在会自动创建。
        """

        # 统一转成 Path，后续拼接/判断/替换都方便
        self.data_file = Path(data_file)

        # 确保父目录和空文件存在
        self._ensure_storage()

    # ------------------------------------------------------------------
    # 内部方法
    # ------------------------------------------------------------------

    def _ensure_storage(self) -> None:
        """确保数据文件存在；不存在就创建空数组。"""

        # parents=True：父目录逐级创建
        # exist_ok=True：目录已存在不报错
        self.data_file.parent.mkdir(parents=True, exist_ok=True)

        if not self.data_file.exists():
            self._write_all([])
            logger.debug("created empty storage: %s", self.data_file)

    def _read_all(self) -> list[Experiment]:
        """读取并校验所有记录。

        任何底层错误都包装成 StorageError，并用 from exc 保留原因。
        """

        try:
            text = self.data_file.read_text(encoding="utf-8")
        except OSError as exc:
            raise StorageError(f"读取数据文件失败: {self.data_file}") from exc

        # 空文件当成空列表
        if not text.strip():
            return []

        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            raise StorageError(f"数据文件不是合法 JSON: {self.data_file}") from exc

        if not isinstance(raw, list):
            raise StorageError("数据文件的顶层必须是列表")

        experiments: list[Experiment] = []
        for index, item in enumerate(raw):
            if not isinstance(item, dict):
                raise StorageError(f"第 {index} 条记录不是 JSON 对象")
            try:
                experiments.append(Experiment.from_dict(item))
            except ValidationError as exc:
                raise StorageError(f"第 {index} 条记录校验失败: {exc}") from exc

        logger.debug("read %d experiments from %s", len(experiments), self.data_file)
        return experiments

    def _write_all(self, experiments: Iterable[Experiment]) -> None:
        """把所有记录写回 JSON 文件。

        使用 atomic_write 上下文管理器：
        - 进入时打开 .tmp 文件
        - 正常退出时 replace 成正式文件
        - 异常时删除 .tmp，不破坏正式文件
        """

        # 先把 iterable 物化成 list：既需要 len 做日志，也需要序列化
        items = list(experiments)
        payload = [experiment.to_dict() for experiment in items]

        try:
            # with 结束后 atomic_write 会做原子替换
            with atomic_write(self.data_file) as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
        except OSError as exc:
            raise StorageError(f"写入数据文件失败: {self.data_file}") from exc

        logger.debug("wrote %d experiments to %s", len(payload), self.data_file)

    # ------------------------------------------------------------------
    # 对外接口
    # ------------------------------------------------------------------

    def add(self, experiment: Experiment) -> Experiment:
        """添加一条实验记录，返回同一个对象。"""

        if not isinstance(experiment, Experiment):
            raise TypeError("add() 只接受 Experiment 对象")

        experiments = self._read_all()

        # ID 必须唯一；重复说明调用方逻辑有问题
        if any(item.experiment_id == experiment.experiment_id for item in experiments):
            raise StorageError(f"实验 ID 已存在: {experiment.experiment_id}")

        experiments.append(experiment)
        self._write_all(experiments)
        return experiment

    def list_all(self) -> list[Experiment]:
        """返回所有实验记录（新列表）。"""
        return self._read_all()

    def iter_all(self) -> Iterator[Experiment]:
        """逐条产出实验记录。

        这是生成器：调用方每 next() 一次，才处理下一条。
        好处：调用方可以提前 break，不必等整个列表处理完；
        坏处：底层 _read_all 仍然一次性读取 JSON，内存没有真正省。
        真正的流式读取见 examples/day5_generators.py 的 JSONL 示例。
        """

        for experiment in self._read_all():
            yield experiment

    def find_by_id(self, experiment_id: str) -> Experiment:
        """按 ID 查找；找不到抛 ExperimentNotFoundError。"""
        for experiment in self._read_all():
            if experiment.experiment_id == experiment_id:
                return experiment
        raise ExperimentNotFoundError(f"找不到实验: {experiment_id}")

    def delete(self, experiment_id: str) -> Experiment:
        """按 ID 删除并返回被删除的记录。"""
        experiments = self._read_all()

        for index, experiment in enumerate(experiments):
            if experiment.experiment_id == experiment_id:
                deleted = experiments.pop(index)
                self._write_all(experiments)
                return deleted

        raise ExperimentNotFoundError(f"找不到实验: {experiment_id}")

    def count(self) -> int:
        """返回记录数量。"""
        return len(self._read_all())
