#!/usr/bin/env python3
"""
W2 实验记录器入口。

运行示例：

    python3 main.py --help
    python3 main.py list
    python3 main.py summary

为什么用 raise SystemExit(main())？
- main() 返回整数退出码：0 成功，1 业务错误，2 未预期错误。
- SystemExit 让 shell 能拿到这个退出码。
- 不要用 sys.exit() 以外的隐式退出；显式返回码更工程化。
"""

from exp_tracker.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
