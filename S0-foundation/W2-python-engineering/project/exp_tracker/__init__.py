"""
exp_tracker
===========

W2 版本的实验记录器包。

对外暴露：
- Experiment / Summary：数据模型
- JsonExperimentStore：JSON 存储
- ExperimentService：业务逻辑
- 异常层级
"""

from .errors import (
    ExperimentNotFoundError,
    ExperimentTrackerError,
    StorageError,
    ValidationError,
)
from .models import Experiment, Summary
from .service import ExperimentService
from .storage import JsonExperimentStore

__all__ = [
    "ExperimentTrackerError",
    "ValidationError",
    "StorageError",
    "ExperimentNotFoundError",
    "Experiment",
    "Summary",
    "JsonExperimentStore",
    "ExperimentService",
]
