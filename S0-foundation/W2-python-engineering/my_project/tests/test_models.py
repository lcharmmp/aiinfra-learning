"""
Experiment / Summary 的单元测试。

运行方式（在 project/ 目录下）：

    python3 -m unittest tests.test_models -v

W2 重点：
- dataclass 自动生成的 __init__/__repr__ 是否可用
- field(default_factory=...) 是否让每个实例拿到独立 ID
- __post_init__ 的转换和校验
- asdict/from_dict 往返
- __eq__ 是否仍然按 ID
"""

import unittest
from dataclasses import FrozenInstanceError

from exp_tracker.errors import ValidationError
from exp_tracker.models import Experiment, Summary


def make_experiment(**overrides):
    """构造一条测试用实验；overrides 替换个别字段。"""

    data = {
        "name": "demo-exp",
        "model": "Qwen2.5-7B",
        "learning_rate": 1e-4,
        "batch_size": 8,
        "accuracy": 0.923,
        "loss": 0.214,
        "notes": "unit test",
        "experiment_id": "test0001",
        "created_at": "2026-11-23T09:00:00",
    }
    data.update(overrides)
    return Experiment(**data)


class TestExperiment(unittest.TestCase):
    def test_valid_experiment(self):
        exp = make_experiment()
        self.assertEqual(exp.experiment_id, "test0001")
        self.assertEqual(exp.name, "demo-exp")
        self.assertAlmostEqual(exp.accuracy, 0.923)
        self.assertTrue(exp.is_successful)

    def test_default_id_and_time_are_independent(self):
        """两个不传 ID 的实例应拿到不同的 ID。"""
        a = make_experiment(experiment_id=None, created_at=None)
        b = make_experiment(experiment_id=None, created_at=None)
        self.assertNotEqual(a.experiment_id, b.experiment_id)
        self.assertTrue(a.created_at)

    def test_invalid_accuracy(self):
        with self.assertRaises(ValidationError):
            make_experiment(accuracy=1.5)

    def test_invalid_learning_rate(self):
        with self.assertRaises(ValidationError):
            make_experiment(learning_rate=0)

    def test_empty_name(self):
        with self.assertRaises(ValidationError):
            make_experiment(name="   ")

    def test_to_from_dict_roundtrip(self):
        exp = make_experiment()
        restored = Experiment.from_dict(exp.to_dict())
        self.assertEqual(exp, restored)
        self.assertEqual(exp.to_dict(), restored.to_dict())

    def test_from_dict_missing_key(self):
        with self.assertRaises(ValidationError):
            Experiment.from_dict({"name": "x"})

    def test_equality_by_id(self):
        a = make_experiment()
        b = make_experiment(name="other-name")
        c = make_experiment(experiment_id="test0002")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_repr_contains_id(self):
        exp = make_experiment()
        self.assertIn("test0001", repr(exp))

    def test_summary_is_frozen(self):
        summary = Summary(
            count=1,
            best_accuracy=0.9,
            best_experiment="demo",
            average_loss=0.1,
            models=("Qwen2.5-7B",),
        )
        # frozen=True：不能重新赋值
        with self.assertRaises(FrozenInstanceError):
            summary.count = 2  # type: ignore[misc]


if __name__ == "__main__":
    unittest.main()
