"""
Day 6 示例：logging 与 argparse。

运行方式（在 W2 目录下）：

    python3 examples/day6_logging_argparse.py

覆盖：
- logging 的级别、格式、输出流
- logger.debug/info/warning/error/exception
- 异常日志带 traceback
- argparse 子命令
- parse_args(argv) 便于测试
"""

from __future__ import annotations

import argparse
import logging
import sys


# ----------------------------------------------------------------------
# 1. logging 基础
# ----------------------------------------------------------------------
def demo_logging() -> None:
    """演示日志级别和格式。"""

    # basicConfig 配置根 logger
    # level=DEBUG：输出 DEBUG 及以上
    # format：时间 级别 模块名: 消息
    # stream=sys.stdout：输出到标准输出（默认是 stderr）
    # force=True：重复调用时重新配置
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stdout,
        force=True,
    )

    logger = logging.getLogger("day6")
    logger.debug("debug：细节，开发时看")
    logger.info("info：正常流程")
    logger.warning("warning：可能有问题")
    logger.error("error：出错了")

    try:
        # 故意触发异常
        1 / 0
    except ZeroDivisionError:
        # exception：记录 ERROR + 完整 traceback
        logger.exception("除零异常")


# ----------------------------------------------------------------------
# 2. argparse 子命令
# ----------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    """构建一个迷你 CLI。"""
    parser = argparse.ArgumentParser(
        prog="mini",
        description="logging/argparse 示例",
    )

    # 全局参数：放在子命令前面
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="输出 DEBUG 日志",
    )

    # 子命令
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="添加条目")
    add_parser.add_argument("--name", required=True, help="条目名")
    add_parser.add_argument(
        "--count",
        type=int,
        default=1,
        help="数量（默认 1）",
    )

    subparsers.add_parser("list", help="列出条目")

    return parser


def run(argv: list[str] | None = None) -> int:
    """解析参数并执行；返回退出码。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    logger = logging.getLogger("day6")
    logger.debug("parsed args: %s", args)

    if args.command == "add":
        print(f"add: name={args.name}, count={args.count}")
        return 0

    if args.command == "list":
        print("list: 这里可以读取并打印条目")
        return 0

    # argparse 的 required=True 已经保证不会走到这里
    print(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    print("1. logging")
    demo_logging()
    print()

    print("2. argparse")
    # 直接传 argv 列表，方便在脚本/测试里调用
    # 等价于命令行：python demo.py add --name demo --count 3
    run(["add", "--name", "demo", "--count", "3"])
    run(["list"])
    print()

    print("3. --help")
    # --help 会打印帮助并抛出 SystemExit；这里捕获一下，避免脚本中断
    try:
        run(["--help"])
    except SystemExit:
        pass
