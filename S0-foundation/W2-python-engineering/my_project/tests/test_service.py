"""
ExperimentService 的单元测试。

W2 重点：
- summary 返回 Summary dataclass
- iter_experiments 返回生成器
- @timed 装饰器用 functools.wraps 保留函数名
"""
#temp:
import logging
from venv import logger
#
# logging.basicConfig(level=logging.DEBUG)

logging.basicConfig(
    # level：输出该级别及以上
    level=logging.DEBUG,
    # format：时间 级别 logger名: 消息
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    # force=True：重复调用时重新配置（Python 3.8+）
    force=True,
)

logger = logging.getLogger(__name__)
print(logging.basicConfig)
import tempfile
import unittest
from pathlib import Path

from exp_tracker.errors import ExperimentNotFoundError, ValidationError
from exp_tracker.service import ExperimentService
from exp_tracker.storage import JsonExperimentStore


class TestExperimentService(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        data_file = Path(self.temp_dir.name) / "experiments.json"
        self.store = JsonExperimentStore(data_file)
        self.service = ExperimentService(self.store)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _add(self, name="exp-a", model="Qwen2.5-7B", accuracy=0.9, loss=0.2):
        return self.service.add(
            name=name,
            model=model,
            learning_rate=1e-4,
            batch_size=8,
            accuracy=accuracy,
            loss=loss,
            notes="",
        )

    def test_summary_empty(self):
        summary = self.service.summary()
        self.assertEqual(summary.count, 0)
        self.assertIsNone(summary.best_accuracy)
        self.assertIsNone(summary.average_loss)
        self.assertEqual(summary.models, ())

    def test_add_and_list(self):
        exp = self._add()
        experiments = self.service.list_experiments()
        self.assertEqual(len(experiments), 1)
        self.assertEqual(experiments[0], exp)

    def test_iter_experiments(self):
        self._add(name="a")
        self._add(name="b")
        names = [experiment.name for experiment in self.service.iter_experiments()]
        self.assertEqual(names, ["a", "b"])

    def test_summary(self):
        self._add(name="a", accuracy=0.8, loss=0.3)
        self._add(name="b", accuracy=0.95, loss=0.1)

        summary = self.service.summary()
        self.assertEqual(summary.count, 2)
        self.assertAlmostEqual(summary.best_accuracy, 0.95)
        self.assertAlmostEqual(summary.average_loss, 0.2)
        self.assertEqual(summary.models, ("Qwen2.5-7B",))

    def test_find_and_delete(self):
        logger.debug('begin-----------------------debugon11302026')
        exp = self._add()
        logger.debug('1--------------------------')
        found = self.service.find_by_id(exp.experiment_id)
        logger.debug(f'2-------------------------found=={found.name}eq?{found==exp}')
        self.assertEqual(found, exp)
        logger.debug('3--------------------------')

        print(found.name)
        self.service.delete_by_id(exp.experiment_id)
        self.assertEqual(self.service.list_experiments(), [])

        with self.assertRaises(ExperimentNotFoundError):
            self.service.find_by_id(exp.experiment_id)

    def test_validation_error_does_not_store(self):
        with self.assertRaises(ValidationError):
            self.service.add(
                name="bad",
                model="m",
                learning_rate=1e-4,
                batch_size=8,
                accuracy=2.0,
                loss=0.1,
            )
        self.assertEqual(self.service.list_experiments(), [])

    def test_timed_preserves_function_name(self):
        """functools.wraps 应保留原函数名。"""
        self.assertEqual(
            ExperimentService.add.__name__,
            "add",
        )


if __name__ == "__main__":
    unittest.main()
