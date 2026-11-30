"""
CLI 的单元测试。

W2 重点：
- build_parser 能正确解析子命令和参数
- main(argv) 可以传入自己的参数列表，便于测试
- 业务错误返回 1，成功返回 0
"""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from exp_tracker.cli import build_parser, main
from exp_tracker.models import Experiment
from exp_tracker.storage import JsonExperimentStore


class TestCli(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "experiments.json"

    def tearDown(self):
        self.temp_dir.cleanup()

    def _run(self, *args):
        """执行 main，并捕获 stdout/stderr。"""
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["--data-file", str(self.data_file), *args])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_parser_add(self):
        parser = build_parser()
        args = parser.parse_args(
            [
                "--data-file",
                "x.json",
                "add",
                "--name",
                "demo",
                "--model",
                "Qwen2.5-7B",
                "--lr",
                "0.0001",
                "--batch-size",
                "8",
                "--accuracy",
                "0.9",
                "--loss",
                "0.2",
            ]
        )
        self.assertEqual(args.command, "add")
        self.assertEqual(args.batch_size, 8)
        self.assertEqual(args.data_file, Path("x.json"))

    def test_list_empty(self):
        code, out, err = self._run("list")
        self.assertEqual(code, 0)
        self.assertIn("暂无实验记录", out)
        self.assertEqual(err, "")

    def test_add_then_list_and_summary(self):
        code, out, err = self._run(
            "add",
            "--name",
            "demo",
            "--model",
            "Qwen2.5-7B",
            "--lr",
            "0.0001",
            "--batch-size",
            "8",
            "--accuracy",
            "0.9",
            "--loss",
            "0.2",
        )
        self.assertEqual(code, 0)
        self.assertIn("已添加", out)
        self.assertEqual(err, "")

        code, out, err = self._run("list")
        self.assertEqual(code, 0)
        self.assertIn("demo", out)
        self.assertIn("共 1 条实验记录", out)

        code, out, err = self._run("summary")
        self.assertEqual(code, 0)
        self.assertIn("实验总数: 1", out)
        self.assertIn("最高准确率: 0.900", out)

    def test_find_missing_returns_1(self):
        code, out, err = self._run("find", "--id", "missing")
        self.assertEqual(code, 1)
        self.assertIn("错误", err)

    def test_delete_with_yes(self):
        # 先用 store 写入一条固定 ID 的记录
        store = JsonExperimentStore(self.data_file)
        store.add(
            Experiment(
                name="to-delete",
                model="Qwen2.5-7B",
                learning_rate=1e-4,
                batch_size=8,
                accuracy=0.9,
                loss=0.2,
                experiment_id="cli00001",
            )
        )

        code, out, err = self._run("delete", "--id", "cli00001", "--yes")
        self.assertEqual(code, 0)
        self.assertIn("已删除", out)

        code, out, err = self._run("list")
        self.assertEqual(code, 0)
        self.assertIn("暂无实验记录", out)


if __name__ == "__main__":
    unittest.main()
