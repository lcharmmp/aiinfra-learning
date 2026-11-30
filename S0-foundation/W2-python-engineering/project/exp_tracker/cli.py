"""
exp_tracker.cli
===============

W2 的 CLI：用 argparse 的“子命令”替代 W1 的菜单。

用法：

    python main.py add --name qwen --model Qwen2.5-7B ...
    python main.py list
    python main.py find --id demo0001
    python main.py delete --id demo0001 --yes
    python main.py summary
    python main.py --verbose list

设计：
- build_parser() 只负责定义参数，方便单元测试。
- main(argv) 接收参数列表，默认用 sys.argv；测试可以传自己的列表。
- 业务异常打友好提示；未预期异常记录 traceback 并返回 2。
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable
from pathlib import Path

from .errors import ExperimentTrackerError
from .logging_config import configure_logging
from .service import ExperimentService
from .storage import JsonExperimentStore

logger = logging.getLogger(__name__)

# 数据文件位置：基于代码文件位置计算，和当前工作目录无关
DEFAULT_DATA_FILE = (
    Path(__file__).resolve().parent.parent / "data" / "experiments.json"
)


def build_parser() -> argparse.ArgumentParser:
    """构建 argparse 解析器。

    单独抽成函数，测试可以只测参数解析，不执行真实业务。
    """

    parser = argparse.ArgumentParser(
        prog="exp-tracker",
        description="实验记录器：记录、查看、删除模型实验。",
    )

    # 全局参数：写在子命令前面，例如 python main.py --verbose list
    parser.add_argument(
        "--data-file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="JSON 数据文件路径（默认: %(default)s）",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="输出 DEBUG 日志",
    )

    # 子命令：dest 保存子命令名，required=True 要求必须选一个
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add 子命令
    add_parser = subparsers.add_parser("add", help="新增实验")
    add_parser.add_argument("--name", required=True, help="实验名")
    add_parser.add_argument("--model", required=True, help="模型名")
    add_parser.add_argument(
        "--lr", type=float, required=True, help="学习率，例如 0.0001"
    )
    add_parser.add_argument(
        "--batch-size", type=int, required=True, help="batch size，正整数"
    )
    add_parser.add_argument(
        "--accuracy", type=float, required=True, help="准确率，0~1"
    )
    add_parser.add_argument("--loss", type=float, required=True, help="loss，>=0")
    add_parser.add_argument("--notes", default="", help="备注（可选）")

    # list 子命令
    subparsers.add_parser("list", help="查看全部实验")

    # find 子命令
    find_parser = subparsers.add_parser("find", help="按 ID 查找")
    find_parser.add_argument(
        "--id", dest="experiment_id", required=True, help="实验 ID"
    )

    # delete 子命令
    delete_parser = subparsers.add_parser("delete", help="按 ID 删除")
    delete_parser.add_argument(
        "--id", dest="experiment_id", required=True, help="实验 ID"
    )
    delete_parser.add_argument(
        "--yes", action="store_true", help="跳过删除确认"
    )

    # summary 子命令
    subparsers.add_parser("summary", help="汇总统计")

    return parser


def _handle_add(service: ExperimentService, args: argparse.Namespace) -> int:
    """处理 add 子命令。"""

    experiment = service.add_experiment(
        name=args.name,
        model=args.model,
        learning_rate=args.lr,
        batch_size=args.batch_size,
        accuracy=args.accuracy,
        loss=args.loss,
        notes=args.notes,
    )
    print("已添加：")
    print(experiment.summary())
    return 0


def _handle_list(service: ExperimentService, args: argparse.Namespace) -> int:
    """处理 list 子命令；用生成器逐条输出。"""

    count = 0
    for experiment in service.iter_experiments():
        print(experiment.summary())
        count += 1

    if count == 0:
        print("暂无实验记录。")
    else:
        print(f"\n共 {count} 条实验记录。")
    return 0


def _handle_find(service: ExperimentService, args: argparse.Namespace) -> int:
    """处理 find 子命令。"""

    experiment = service.find_experiment(args.experiment_id)
    print("找到：")
    print(experiment.summary())
    return 0


def _handle_delete(service: ExperimentService, args: argparse.Namespace) -> int:
    """处理 delete 子命令。"""

    experiment = service.find_experiment(args.experiment_id)
    print("将要删除：")
    print(experiment.summary())

    if not args.yes:
        confirm = input("确认删除？(y/N): ").strip().lower()
        if confirm != "y":
            print("已取消。")
            return 0

    service.delete_experiment(args.experiment_id)
    print("已删除。")
    return 0


def _handle_summary(service: ExperimentService, args: argparse.Namespace) -> int:
    """处理 summary 子命令。"""

    summary = service.summary()
    print(f"实验总数: {summary.count}")

    if summary.count == 0:
        print("还没有数据。")
        return 0

    # Summary 的字段是可选的；这里做一次显式检查，既安全也方便 mypy
    if summary.best_accuracy is None or summary.average_loss is None:
        print("汇总数据不完整。")
        return 1

    print(f"最高准确率: {summary.best_accuracy:.3f}（{summary.best_experiment}）")
    print(f"平均 loss: {summary.average_loss:.4f}")
    print(f"涉及模型: {', '.join(summary.models)}")
    return 0


# 子命令名 -> 处理函数
Handler = Callable[[ExperimentService, argparse.Namespace], int]
HANDLERS: dict[str, Handler] = {
    "add": _handle_add,
    "list": _handle_list,
    "find": _handle_find,
    "delete": _handle_delete,
    "summary": _handle_summary,
}


def main(argv: list[str] | None = None) -> int:
    """程序入口；返回退出码。

    argv=None 时 argparse 自动使用 sys.argv[1:]；
    测试可以传 ["--data-file", ..., "list"]。
    """

    parser = build_parser()
    args = parser.parse_args(argv)

    configure_logging(args.verbose)
    logger.debug("parsed args: %s", args)

    store = JsonExperimentStore(args.data_file)
    service = ExperimentService(store)

    handler = HANDLERS[args.command]

    try:
        return handler(service, args)
    except ExperimentTrackerError as exc:
        # 业务异常：用户能理解，打印一行提示即可
        print(f"错误: {exc}", file=sys.stderr)
        logger.debug("business error: %s", exc, exc_info=True)
        return 1
    except Exception:
        # 未预期异常：记录完整 traceback，返回 2
        # 这不是“吞异常”，而是在程序边界统一处理
        logger.exception("unexpected error")
        print("发生未预期错误，请加 --verbose 查看日志。", file=sys.stderr)
        return 2
