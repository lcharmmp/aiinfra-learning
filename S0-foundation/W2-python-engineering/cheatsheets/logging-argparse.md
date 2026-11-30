# logging / argparse 一页纸

---

## logging

### 最小用法

```python
import logging

logger = logging.getLogger(__name__)

logger.debug("细节")
logger.info("正常流程")
logger.warning("可能有问题")
logger.error("出错了")

try:
    1 / 0
except ZeroDivisionError:
    logger.exception("除零")   # ERROR + traceback
```

### 配置

```python
logging.basicConfig(
    # level：输出该级别及以上
    level=logging.DEBUG,
    # format：时间 级别 logger名: 消息
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    # force=True：重复调用时重新配置
    force=True,
)
```

级别：

| 级别 | 数值 | 用途 |
|---|---|---|
| DEBUG | 10 | 调试 |
| INFO | 20 | 正常流程 |
| WARNING | 30 | 可能有问题 |
| ERROR | 40 | 错误 |
| CRITICAL | 50 | 严重错误 |

### 常用模式

```python
# 模块级 logger
logger = logging.getLogger(__name__)

# 业务错误：用户能理解
logger.debug("business error: %s", exc)

# 未预期异常：完整 traceback
logger.exception("unexpected error")

# 不要记录密钥/大对象/用户隐私
logger.info("added experiment %s", experiment_id)
```

### 坑

- `basicConfig` 只在没有 handler 时生效；用 `force=True`。
- 日志默认输出到 stderr；`print` 输出到 stdout。
- `logger.exception` 只能在 `except` 块里用。
- 不要用 `print` 记录内部状态。
- 不要 `logger.info(f"data={data}")` 拼大对象；用惰性 `%s` 参数。

---

## argparse

### 子命令模板

```python
import argparse

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="exp-tracker",
        description="实验记录器",
    )

    # 全局参数：写在子命令前面
    parser.add_argument("--data-file", type=Path, default=DEFAULT_DATA_FILE)
    parser.add_argument("--verbose", action="store_true")

    # 子命令
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="新增")
    add_parser.add_argument("--name", required=True)
    add_parser.add_argument("--count", type=int, default=1)

    subparsers.add_parser("list", help="列表")

    return parser
```

### 参数选项

| 选项 | 含义 |
|---|---|
| `required=True` | 必填 |
| `type=int` / `type=float` / `type=Path` | 自动转换类型 |
| `default=...` | 默认值 |
| `action="store_true"` | 开关，出现为 True |
| `dest="experiment_id"` | 改变保存的属性名 |
| `choices=[...]` | 限定取值 |
| `help="..."` | 帮助文本 |

### 使用

```bash
# 全局参数在前
python3 main.py --verbose --data-file /tmp/e.json list

# 子命令参数在后
python3 main.py add --name demo --count 3
```

`main(argv)`：

```python
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ...
    return 0
```

- `argv=None`：使用 `sys.argv[1:]`。
- `argv=[...]`：测试传入固定参数。

### 退出码

| 退出码 | 含义 |
|---|---|
| 0 | 成功 |
| 1 | 业务错误 |
| 2 | 未预期错误 / argparse 参数错误 |

入口：

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

### 坑

- 全局参数写在子命令后面 → `unrecognized arguments`。
- 在业务函数里 `sys.exit()` → 测试无法捕获；让 `main()` 返回整数。
- `type=float` 解析失败会 `SystemExit(2)`，不需要手动捕获。
- `dest` 不写时，`--batch-size` 保存为 `args.batch_size`（短横线转下划线）。
