# Day 6 · logging + argparse

> 阶段：S0 地基期 · W2 第 6 天
> 日期：2026-11-28（周六）
> 今日交付：`logging_config.py`；argparse 子命令 CLI；CLI 测试

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾生成器 | 口述 `iter_all` 的作用 |
| 0:15 - 1:00 | logging 级别/格式/handler/exception | 跑通日志示例 |
| 1:00 - 1:40 | argparse 子命令/参数/退出码 | 写一个迷你 CLI |
| 1:40 - 2:40 | 改造项目 CLI | add/list/find/delete/summary |
| 2:40 - 3:00 | CLI 测试 + 提交 | 全绿 + commit |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. 为什么不用 `print`

`print` 的问题：

- 没有级别，不能按需过滤。
- 没有时间/模块名/行号。
- 不能同时输出到控制台和文件。
- 不能方便地记录完整 traceback。
- 业务输出和调试信息混在一起。

`logging` 解决这些问题：

```python
import logging

logger = logging.getLogger(__name__)   # 用模块名作为 logger 名
logger.debug("细节")
logger.info("正常流程")
logger.warning("可能有问题")
logger.error("出错了")
logger.exception("异常 + traceback")   # 只能在 except 块里用
```

---

## 2. 级别与配置

| 级别 | 数值 | 用途 |
|---|---|---|
| DEBUG | 10 | 调试细节 |
| INFO | 20 | 正常流程 |
| WARNING | 30 | 可能有问题 |
| ERROR | 40 | 出错了 |
| CRITICAL | 50 | 严重错误 |

`basicConfig` 配置根 logger：

```python
import logging

logging.basicConfig(
    # level：输出该级别及以上
    level=logging.DEBUG,
    # format：时间 级别 logger名: 消息
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    # force=True：重复调用时重新配置（Python 3.8+）
    force=True,
)
```

W2 的 `logging_config.py`：

```python
import logging

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configure_logging(verbose: bool = False) -> None:
    # --verbose 时 DEBUG；默认 WARNING，保持 CLI 输出干净
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(level=level, format=LOG_FORMAT, force=True)
```

为什么默认 WARNING：

- `timed` 装饰器在 INFO 记录耗时；默认不显示，避免每次命令都刷日志。
- `--verbose` 时 DEBUG，能看到所有细节。
- 业务错误由 CLI 自己打印，不依赖 logging。

---

## 3. `logger.exception`

```python
try:
    1 / 0
except ZeroDivisionError:
    logger.exception("除零异常")
```

`logger.exception` 等价于：

```python
logger.error("除零异常", exc_info=True)
```

它会记录 ERROR 级别 + 完整 traceback。**只能在 `except` 块里用**，否则 `exc_info` 没有当前异常。

CLI 的边界处理：

```python
except ExperimentTrackerError as exc:
    # 业务异常：用户能理解，打印一行
    print(f"错误: {exc}", file=sys.stderr)
    return 1
except Exception:
    # 未预期异常：记录 traceback，返回 2
    logger.exception("unexpected error")
    print("发生未预期错误，请加 --verbose 查看日志。", file=sys.stderr)
    return 2
```

这不是“吞异常”，而是在程序边界统一处理：记录完整堆栈 + 给用户可读提示 + 返回退出码。

---

## 4. argparse 基础

```python
import argparse

parser = argparse.ArgumentParser(
    prog="exp-tracker",             # 程序名，显示在帮助里
    description="实验记录器",        # 帮助描述
)

# 全局参数
parser.add_argument(
    "--verbose",                    # 长选项
    action="store_true",            # 出现时为 True，否则 False
    help="输出 DEBUG 日志",
)

# 子命令
subparsers = parser.add_subparsers(
    dest="command",                 # 子命令名保存到 args.command
    required=True,                  # 必须选一个子命令
)

add_parser = subparsers.add_parser("add", help="新增实验")
add_parser.add_argument("--name", required=True, help="实验名")
add_parser.add_argument("--count", type=int, default=1, help="数量")

args = parser.parse_args()
print(args.command, args.name, args.count)
```

常用参数：

| 参数 | 含义 |
|---|---|
| `required=True` | 必填 |
| `type=int` / `type=float` / `type=Path` | 自动转换类型 |
| `default=...` | 默认值 |
| `action="store_true"` | 开关，出现为 True |
| `dest="experiment_id"` | 改变保存的属性名 |
| `nargs="?"` / `nargs="+"` | 可选/一个或多个参数（W2 不展开） |
| `choices=[...]` | 限定取值 |

---

## 5. 项目 CLI 设计

```bash
# 全局参数写在子命令前面
python3 main.py --verbose --data-file /tmp/e.json list

# 子命令参数写在子命令后面
python3 main.py add --name demo --model Qwen2.5-7B --lr 0.0001 \
  --batch-size 8 --accuracy 0.9 --loss 0.2
```

为什么全局参数要写在前面：

- argparse 按位置解析；`--data-file` 定义在子命令之前。
- 如果写成 `python3 main.py list --data-file ...`，子命令 `list` 不认识 `--data-file`，会报 `unrecognized arguments`。

W2 的 `cli.py`：

```python
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="exp-tracker")
    parser.add_argument("--data-file", type=Path, default=DEFAULT_DATA_FILE)
    parser.add_argument("--verbose", action="store_true")
    subparsers = parser.add_subparsers(dest="command", required=True)
    # add/list/find/delete/summary...
    return parser
```

`build_parser()` 单独抽出来，测试可以只测参数解析：

```python
parser = build_parser()
args = parser.parse_args(["--data-file", "x.json", "add", "--name", "n", ...])
assert args.command == "add"
```

`main(argv)` 接收参数列表：

```python
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ...
```

- `argv=None`：argparse 使用 `sys.argv[1:]`。
- `argv=[...]`：测试传入固定参数，不依赖命令行。

---

## 6. 退出码

| 退出码 | 含义 |
|---|---|
| 0 | 成功 |
| 1 | 业务错误（校验失败、找不到记录、JSON 损坏） |
| 2 | 未预期错误（程序 bug） |

`main.py`：

```python
from exp_tracker.cli import main

if __name__ == "__main__":
    # main() 返回退出码；SystemExit 让 shell 能拿到
    raise SystemExit(main())
```

测试：

```python
code = main(["--data-file", str(path), "find", "--id", "missing"])
assert code == 1
```

不要在业务函数里 `sys.exit()`：它会直接终止进程，测试无法捕获。让 `main()` 返回整数，由入口负责 `SystemExit`。

---

## 7. 跑示例

```bash
# cd：进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 运行 logging/argparse 示例
python3 examples/day6_logging_argparse.py
```

示例覆盖：日志级别、格式、`logger.exception`、argparse 子命令、`parse_args(argv)`。

---

## 8. 跑项目 CLI 与测试

```bash
# 回到项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# 查看帮助
# --help：argparse 自动生成；-h 是短选项
python3 main.py --help

# 列表
python3 main.py list

# 汇总
python3 main.py summary

# 带 DEBUG 日志
# --verbose：全局参数，写在子命令前
python3 main.py --verbose list

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v
```

提交：

```bash
# git add：暂存 CLI/logging/tests
git add exp_tracker/cli.py exp_tracker/logging_config.py exp_tracker/__init__.py tests/

# git commit：提交
# -m：提交说明
git commit -m "feat: replace menu CLI with argparse subcommands and logging"
```

---

## 9. 明日预告

Day 7 是收尾日：

- 跑全部测试 + mypy
- 按 W2 出口标准逐项自测
- 补 README
- 打 `v0.2.0` tag
- 写周总结

---

## 10. 复盘问答

> 这些问题来自 logging/argparse。先自己答，再看解析。

### Q1. 为什么日志默认不显示？

W2 默认级别是 WARNING：

- `logger.debug/info` 不显示。
- `logger.warning/error/exception` 显示。

这样 CLI 正常输出干净；要看细节加 `--verbose`（切到 DEBUG）。如果默认 INFO，`@timed` 每次执行都会打印耗时，CLI 输出会很吵。

### Q2. 为什么重复调用 `basicConfig` 没效果？

`basicConfig` 只在根 logger 没有 handler 时生效。第二次调用默认什么都不做。

解决：

- Python 3.8+ 用 `force=True` 重新配置。
- 或手动移除 handler。
- 或使用 `dictConfig`。

W2 的 `configure_logging` 用 `force=True`，测试里多次调用 `main()` 也不会失效。

### Q3. logging 的日志为什么出现在 stderr？

`basicConfig` 默认 `StreamHandler(sys.stderr)`。所以：

- `print` 的结果在 stdout。
- 日志默认在 stderr。
- 管道/重定向时可以分开处理。

如果想输出到 stdout：

```python
logging.basicConfig(stream=sys.stdout, ...)
```

W2 保持默认（stderr），CLI 结果（print）和日志分开。

### Q4. `logger.exception` 和 `logger.error` 的区别？

- `logger.error("msg")`：只记录消息。
- `logger.exception("msg")`：ERROR + 当前异常 traceback；只能在 `except` 块里用。
- `logger.error("msg", exc_info=True)`：等价于 `exception`。

记录异常时用 `exception`，否则你只有一行“出错了”，没有堆栈。

### Q5. 为什么 `--verbose` 写在子命令后面会报错？

argparse 的全局参数定义在子命令之前；子命令解析器不认识父级参数。

```bash
# 正确
python3 main.py --verbose list

# 错误：list 不认识 --verbose
python3 main.py list --verbose
```

如果希望子命令后面也能用，需要把 `--verbose` 同时加到子解析器，或使用 `parents=[common_parser]`。W2 保持“全局参数在前”，简单明确。

### Q6. `type=float` 解析失败会怎样？

argparse 会自动报错并退出（`SystemExit` code 2）：

```text
error: argument --lr: invalid float value: 'abc'
```

这是 argparse 的标准行为，不需要你手动捕获。测试时如果想断言错误，使用 `assertRaises(SystemExit)`。

### Q7. 怎么测试 CLI 的输出？

用 `contextlib.redirect_stdout` / `redirect_stderr`：

```python
import io
from contextlib import redirect_stdout, redirect_stderr

stdout = io.StringIO()
stderr = io.StringIO()
with redirect_stdout(stdout), redirect_stderr(stderr):
    code = main(["--data-file", path, "list"])
```

然后断言 `code`、`stdout.getvalue()`、`stderr.getvalue()`。W2 的 `tests/test_cli.py` 就是这样做的。

### Q8. 为什么不用 `click` / `typer`？

W2 用标准库 `argparse`：

- 2C2G 不用装依赖。
- 理解 CLI 底层机制（参数、子命令、退出码）。
- 以后用 click/typer 时知道它们封装了什么。

工程选择：

- 小工具/学习项目：argparse 足够。
- 复杂 CLI/需要大量交互：click/typer 更省代码。
- 不要为了“看起来高级”引入依赖。
