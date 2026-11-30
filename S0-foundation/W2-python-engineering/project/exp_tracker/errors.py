"""
exp_tracker.errors
==================

W2 继续沿用 W1 的异常层级：

    ExperimentTrackerError
    ├── ValidationError
    ├── StorageError
    └── ExperimentNotFoundError

W2 新增的是“在正确的层抛/捕获异常”：
- models 负责数据不变量 -> ValidationError
- storage 负责持久化失败 -> StorageError
- service/cli 只处理业务异常，不吞程序 bug
"""


class ExperimentTrackerError(Exception):
    """所有业务异常的基类。"""


class ValidationError(ExperimentTrackerError):
    """数据校验失败。"""


class StorageError(ExperimentTrackerError):
    """存储层失败：读写失败、JSON 损坏、ID 重复等。"""


class ExperimentNotFoundError(ExperimentTrackerError):
    """按 ID 找不到实验。"""
