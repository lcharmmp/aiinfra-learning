"""
JsonExperimentStore 的单元测试。

W2 新增：
- iter_all() 是生成器，逐条产出
- atomic_write 不留下 .tmp 文件
"""

import json
import tempfile
import unittest
from pathlib import Path

from exp_tracker.errors import ExperimentNotFoundError, StorageError
from exp_tracker.models import Experiment
from exp_tracker.storage import JsonExperimentStore


def make_experiment(experiment_id="store001"):
    return Experiment(
        name="demo-exp",
        model="Qwen2.5-7B",
        learning_rate=1e-4,
        batch_size=8,
        accuracy=0.923,
        loss=0.214,
        experiment_id=experiment_id,
    )


class TestJsonExperimentStore(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "data" / "experiments.json"
        self.store = JsonExperimentStore(self.data_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initializes_empty_file(self):
        self.assertTrue(self.data_file.exists())
        self.assertEqual(self.store.list_all(), [])

    def test_add_and_list(self):
        exp = make_experiment()
        self.store.add(exp)
        experiments = self.store.list_all()
        self.assertEqual(len(experiments), 1)
        self.assertEqual(experiments[0], exp)

    def test_iter_all(self):
        """iter_all 是生成器：next 一次拿一条，耗尽后 StopIteration。"""
        self.store.add(make_experiment("store001"))
        self.store.add(make_experiment("store002"))

        iterator = self.store.iter_all()
        first = next(iterator)
        second = next(iterator)
        self.assertEqual(first.experiment_id, "store001")
        self.assertEqual(second.experiment_id, "store002")
        with self.assertRaises(StopIteration):
            next(iterator)

    def test_find_by_id(self):
        exp = make_experiment()
        self.store.add(exp)
        self.assertEqual(self.store.find_by_id("store001"), exp)

    def test_find_missing_raises(self):
        with self.assertRaises(ExperimentNotFoundError):
            self.store.find_by_id("missing")

    def test_delete(self):

        exp = make_experiment()
        self.store.add(exp)
        deleted = self.store.delete_by_id("store001")
        self.assertEqual(deleted.experiment_id, "store001")
        self.assertEqual(deleted, exp)
        self.assertEqual(self.store.list_all(), [])

    def test_delete_missing_raises(self):
        with self.assertRaises(ExperimentNotFoundError):
            self.store.delete_by_id("missing")

    def test_duplicate_id_raises(self):
        self.store.add(make_experiment())
        with self.assertRaises(StorageError):
            self.store.add(make_experiment())

    def test_persistence_across_instances(self):
        self.store.add(make_experiment())
        another_store = JsonExperimentStore(self.data_file)
        self.assertEqual(len(another_store.list_all()), 1)

    def test_corrupted_json_raises_storage_error(self):
        self.data_file.write_text("{not valid json", encoding="utf-8")
        with self.assertRaises(StorageError):
            self.store.list_all()

    def test_top_level_must_be_list(self):
        self.data_file.write_text(json.dumps({"name": "x"}), encoding="utf-8")
        with self.assertRaises(StorageError):
            self.store.list_all()

    def test_atomic_write_leaves_no_tmp_file(self):
        self.store.add(make_experiment())
        tmp_file = self.data_file.with_name(self.data_file.name + ".tmp")
        self.assertFalse(tmp_file.exists())


if __name__ == "__main__":
    unittest.main()
