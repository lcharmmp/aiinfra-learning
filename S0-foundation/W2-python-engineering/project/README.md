# 实验记录器 · W2 工程化版

> S0 · W2 主项目
> 目标：在 W1 项目上完成工程化重构：dataclass、类型标注、装饰器、上下文管理器、生成器、logging、argparse。
> 依赖：运行时只用标准库；mypy 是可选开发依赖。

---

## 1. W1 → W2 改了什么

| 主题 | W1 | W2 |
|---|---|---|
| 数据模型 | 普通类，手写 `__init__/__repr__` | `@dataclass`，`field(default_factory=...)`，`__post_init__` |
| 类型 | 基本没有 | 全部公开函数/方法加类型标注 |
| 存储写入 | 手写 `tmp + replace` | `atomic_write` 上下文管理器 |
| 迭代 | `list_all()` 返回整个列表 | 新增 `iter_all()` 生成器 |
| 业务层 | 直接持有具体 store | `Protocol` 描述接口，依赖注入 |
| 计时/日志 | 无 | `@timed`、`logging` |
| CLI | 菜单 + `input()` | `argparse` 子命令 |
| 汇总 | 裸 dict | frozen dataclass `Summary` |

---

## 2. 架构

```text
main.py
   │
   ▼
cli.py（argparse 子命令、日志配置、退出码）
   │
   ▼
service.py（业务用例、Protocol、@timed、Summary）
   │
   ▼
storage.py（JSON 读写、iter_all 生成器、logging）
   │
   ├── utils/context.py      atomic_write 上下文管理器
   ├── utils/decorators.py   timed / log_calls
   └── models.py             Experiment / Summary dataclass
```

依赖方向仍然是单向的：

```text
cli → service → storage → models
                    ↘ utils ↗
```

---

## 3. 运行

### 3.1 查看帮助

```bash
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# --help：argparse 自动生成帮助；-h 是它的短选项
python3 main.py --help

# 子命令帮助：add 后面加 --help
python3 main.py add --help
```

### 3.2 常用命令

```bash
# 新增实验
# --name/--model/--lr/--batch-size/--accuracy/--loss 都是必填
# --notes 可选
python3 main.py add \
  --name w2-demo \
  --model Qwen2.5-7B \
  --lr 0.0001 \
  --batch-size 8 \
  --accuracy 0.92 \
  --loss 0.21 \
  --notes "W2 argparse demo"

# 查看全部
python3 main.py list

# 按 ID 查找；--id 指定实验 ID
python3 main.py find --id demo0001

# 按 ID 删除；--yes 跳过交互确认
python3 main.py delete --id demo0001 --yes

# 汇总统计
python3 main.py summary

# 输出 DEBUG 日志
# --verbose：全局参数，要写在子命令前面
python3 main.py --verbose list

# 指定数据文件
# --data-file：全局参数，接收一个路径
python3 main.py --data-file /tmp/experiments.json list
```

退出码：

| 退出码 | 含义 |
|---|---|
| 0 | 成功 |
| 1 | 业务错误（校验失败、找不到记录、JSON 损坏等） |
| 2 | 未预期错误（程序 bug，日志里有 traceback） |

### 3.3 虚拟环境

```bash
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# -m venv：用 venv 模块创建虚拟环境；.venv 是目录名
python3 -m venv .venv

# source：在当前 shell 执行激活脚本
source .venv/bin/activate

# 运行测试
# -m unittest：运行标准库测试框架
# discover：自动发现测试
# -s tests：从 tests/ 目录开始
# -v：verbose，输出每个用例
python3 -m unittest discover -s tests -v

# 退出虚拟环境
deactivate
```

### 3.4 类型检查

```bash
# 先安装 mypy（可选）
# -m pip：用当前 Python 的 pip 模块
python3 -m pip install mypy

# -m mypy：运行 mypy 模块
# exp_tracker：要检查的包
# --strict：启用严格检查（W2 先跑通，再逐步收紧）
python3 -m mypy exp_tracker --strict
```

如果 `--strict` 报太多，可以先不用 `--strict`：

```bash
# 不加 --strict：先用默认检查级别
python3 -m mypy exp_tracker
```

---

## 4. 目录

```text
project/
├── main.py
├── requirements.txt
├── .gitignore
├── data/experiments.json
├── exp_tracker/
│   ├── __init__.py
│   ├── errors.py
│   ├── models.py            # Experiment / Summary dataclass
│   ├── storage.py           # JSON + atomic_write + iter_all
│   ├── service.py           # Protocol + @timed
│   ├── cli.py               # argparse 子命令
│   ├── logging_config.py
│   └── utils/
│       ├── __init__.py
│       ├── context.py       # atomic_write
│       └── decorators.py    # timed / log_calls
└── tests/
    ├── test_models.py
    ├── test_storage.py
    ├── test_service.py
    └── test_cli.py
```

---

## 5. 设计说明

### 5.1 为什么用 `@dataclass(eq=False)`

dataclass 默认的 `__eq__` 比较所有字段。业务上“同一条实验”由 `experiment_id` 决定，所以关掉自动生成的 `__eq__`，自己按 ID 比较。

### 5.2 为什么用 `field(default_factory=...)`

```python
# 错误：所有实例共享同一个 ID
experiment_id: str = _new_experiment_id()

# 正确：每次创建实例时调用函数，得到新 ID
experiment_id: str = field(default_factory=_new_experiment_id)
```

默认值只在类定义时求值一次；可变对象/需要每次新值的字段必须用 `default_factory`。

### 5.3 为什么 `__post_init__` 还要校验

类型标注不会在运行时强制类型：

```python
Experiment(name=123, ...)   # 语法上仍然能创建
```

`__post_init__` 负责运行时转换和业务校验，保证不变量。

### 5.4 为什么 `summary` 返回 `Summary` 而不是 dict

- 字段固定，IDE 能补全，mypy 能检查。
- `frozen=True` 防止调用方误改查询结果。
- 比裸 dict 更容易演进（加字段时不会悄悄拼错 key）。

### 5.5 为什么用 `Protocol`

service 不需要知道 store 是 JSON、SQLite 还是内存实现；只需要它提供 `add/list_all/iter_all/find_by_id/delete`。测试时可以传假对象。

---

## 6. 练习题

1. 给 `list` 子命令加 `--model` 过滤；service 增加 `list_by_model(model: str) -> list[Experiment]`。
2. 给 `Summary` 加 `by_model` 字段，统计每个模型的实验数/最高准确率。
3. 写一个 `@retry(times=3, delay=0.1)` 参数化装饰器，用在 `storage.add` 上（模拟偶发 OSError）。
4. 把 JSON 数组格式改成 JSONL，实现真正的流式 `iter_all()`。
5. 用 `contextlib.redirect_stdout` 给 CLI 加更多测试。
6. 给 `Experiment` 加 `update` 方法，但保持 `experiment_id` 不可变。

---

## 7. 常见问题

| 现象 | 原因 | 解决 |
|---|---|---|
| `ModuleNotFoundError: exp_tracker` | 不在 `project/` 下运行 | `cd project` 后运行 |
| `mypy` 报 `Missing return statement` | 函数标注了返回类型但没 return | 补 return 或把返回类型改成 `None` |
| `argparse` 报 `unrecognized arguments` | 全局参数写在了子命令后面 | `--verbose`/`--data-file` 写在子命令前 |
| 测试里日志太多 | 默认级别是 WARNING；`logger.exception` 会输出 | 测试不需要断言日志时忽略；或配置 `logging.disable` |
| `Summary` 不能修改 | `frozen=True` | 需要修改就创建新对象，不要改查询结果 |
| `iter_all` 没有省内存 | 底层 `_read_all` 仍一次性读 JSON | 真正流式用 JSONL（Day 5） |
