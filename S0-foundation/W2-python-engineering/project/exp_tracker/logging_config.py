"""
exp_tracker.logging_config
==========================

统一配置 logging。

为什么不用 print？
- print 没有级别，不能按需过滤。
- print 不能自动带时间、模块名、行号。
- print 不能同时输出到文件/控制台。
- logging 可以按 DEBUG/INFO/WARNING/ERROR 过滤。

默认级别用 WARNING：
- 正常运行不输出内部日志，CLI 结果干净。
- --verbose 时切到 DEBUG，能看到 service/storage 的调试信息。
"""

from __future__ import annotations

import logging

# 日志格式：时间 级别 模块名: 消息
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configure_logging(verbose: bool = False) -> None:
    """配置根 logger。

    参数
    ----
    verbose : bool
        True 时输出 DEBUG 级别；False 时只输出 WARNING 及以上。

    force=True：
    - 允许重复调用时重新配置。
    - 测试里多次调用 main() 不会因为已有 handler 而失效。
    """

    level = logging.DEBUG if verbose else logging.WARNING

    logging.basicConfig(
        level=level,
        format=LOG_FORMAT,
        force=True,
    )
