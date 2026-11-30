"""
exp_tracker.utils.context
=========================

上下文管理器示例：原子写入。

用法：

    with atomic_write(path) as file:
        json.dump(payload, file)

进入 with 时拿到临时文件句柄；正常退出时把临时文件 replace 成正式文件；
发生异常时删除临时文件，不破坏正式文件。

为什么用 @contextmanager？
- 用生成器写“进入/退出”逻辑，比手写 __enter__/__exit__ 类更短。
- yield 之前的代码相当于 __enter__，yield 之后的代码相当于 __exit__。
- 异常会抛回 yield 处，可以在 try/except/finally 里处理。
"""

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, TextIO


@contextmanager
def atomic_write(path: Path) -> Iterator[TextIO]:
    """打开临时文件供写入，正常结束后原子替换目标文件。

    参数
    ----
    path : Path
        最终目标文件路径。

    产出
    ----
    TextIO
        临时文件的文本句柄；调用方往里面写内容。

    异常
    ----
    写入/替换失败时抛 OSError；临时文件会被清理。
    """

    # 确保父目录存在；parents=True 逐级创建，exist_ok=True 已存在不报错
    path.parent.mkdir(parents=True, exist_ok=True)

    # 临时文件与目标文件同目录，保证 replace 是同一文件系统内的原子操作
    tmp_path = path.with_name(path.name + ".tmp")

    try:
        # 以文本写模式打开临时文件；with 结束时自动关闭
        with tmp_path.open("w", encoding="utf-8") as file:
            # 把文件句柄交给 with 块内的调用方
            yield file

        # 正常走到这里：临时文件已写完，原子替换正式文件
        tmp_path.replace(path)
    except Exception:
        # 写入/替换失败：删除临时文件，避免留下半成品
        # missing_ok=True：文件不存在也不报错（Python 3.8+）
        tmp_path.unlink(missing_ok=True)
        # 重新抛出异常，让调用方知道失败原因
        raise
