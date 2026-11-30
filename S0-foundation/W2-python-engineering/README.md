# S0 · W2：Python 工程化

> 日期：**2026-11-23（周一）— 2026-11-29（周日）**
> 主线：在 W1 项目上做工程化重构：dataclass、类型标注、装饰器、上下文管理器、生成器、logging、argparse
> 交付：重构后的实验记录器 + 类型检查 + 测试 + 可用的 argparse CLI
> 每天：主任务 3h + 补课复盘 1h；其余时间自行安排

---

## 0. 本周先看这张图

```text
┌─────────────────────────────────────────────────────────────┐
│  W2 主线：从“能跑的小项目”到“可维护的工程代码”                │
│                                                             │
│  Day 1  基线检查 + dataclass 重构 Experiment                 │
│  Day 2  类型标注 + mypy + Protocol                           │
│  Day 3  装饰器：timed / log_calls / retry                    │
│  Day 4  上下文管理器：atomic_write                           │
│  Day 5  迭代器/生成器：iter_all + JSONL 流式读取             │
│  Day 6  logging + argparse 子命令                            │
│  Day 7  补漏、重构、W2 自测、周总结                          │
└─────────────────────────────────────────────────────────────┘
```

本周结束时，项目应该从：

```text
普通类 + 菜单 input() + print() + 全量 list
```

变成：

```text
dataclass + 类型标注 + Protocol + 装饰器 + 上下文管理器
+ 生成器 + logging + argparse 子命令 + 34 个测试
```

---

## 1. 每日时间块

| 时段 | 时长 | 做什么 | 注意 |
|---|---|---|---|
| 主任务 | 3h | 当天教程 + 改项目 + 跑测试 | 只推进当天一个主题 |
| 补课复盘 | 1h | 查漏、写三行、列明天第一件事 | 当天概念当天写进代码 |

建议节奏（可按课表平移，顺序不要变）：

```text
09:00 - 12:00  主任务（中间休息 10 分钟）
21:00 - 22:00  补课与复盘
```

> 3 小时是主任务上限，不是底线。课多的时候优先保主任务 3h，复盘可压缩。

---

## 2. 本周文件地图

| 文件/目录 | 用途 | 什么时候看 |
|---|---|---|
| [`day1-baseline-dataclass.md`](./day1-baseline-dataclass.md) | 周一：基线检查 + dataclass | 11-23 |
| [`day2-type-hints.md`](./day2-type-hints.md) | 周二：类型标注 + mypy + Protocol | 11-24 |
| [`day3-decorators.md`](./day3-decorators.md) | 周三：装饰器 | 11-25 |
| [`day4-context-managers.md`](./day4-context-managers.md) | 周四：上下文管理器 | 11-26 |
| [`day5-generators.md`](./day5-generators.md) | 周五：迭代器/生成器 | 11-27 |
| [`day6-logging-argparse.md`](./day6-logging-argparse.md) | 周六：logging + argparse | 11-28 |
| [`day7-buffer-review.md`](./day7-buffer-review.md) | 周日：补漏、自测、周总结 | 11-29 |
| [`examples/`](./examples/) | 每天的可运行示例 | 看教程时对照跑 |
| [`project/`](./project/) | W2 参考实现（已通过 34 个测试） | 改造时对照 |
| [`cheatsheets/`](./cheatsheets/) | dataclass/类型、装饰器/上下文、日志/argparse | 随时查 |
| [`notes/2026-11-23.md`](./notes/2026-11-23.md) — [`notes/2026-11-29.md`](./notes/2026-11-29.md) | 每天一个日期 note：自查 + 待填笔记 | 每天结束前 |

> **怎么用 `project/`**：W2 的目标是把 W1 的 `project/` 重构到 W2 结构。`W2.../project/` 是参考实现；先自己改 W1 项目，卡住再看参考。不要一开始就复制整个目录。
>
> 如果你在 W1 的 `my_project/` 里练习，把教程里的 `W1.../project` 换成你的目录即可；结构是一样的。

> **复盘问答**：每天教程末尾都有「复盘问答」，回答当天自查项和常见卡点里容易追问的问题。先自己答，再看解析。

---

## 3. 本周每日安排

### Day 1 · 2026-11-23 周一

**主任务（3h）：基线检查 + dataclass**

- 跑 W1 测试，处理两个遗留问题：
  - `tests/test_models.py` 的相对导入；
  - `service.summary()` 里的 `best.id`（当前模型字段是 `experiment_id`）。
- 学 `@dataclass`、`field(default_factory=...)`、`__post_init__`、`frozen=True`、`asdict`。
- 把 `Experiment` 改成 dataclass，新增 frozen `Summary`。
- 跑 `python3 -m unittest discover -s tests -v`。

**复盘（1h）：** 写三行 + dataclass 与普通类的区别。

**交付：** `models.py` 重构完成，测试全绿。

---

### Day 2 · 2026-11-24 周二

**主任务（3h）：类型标注 + mypy + Protocol**

- 基本标注、容器类型、`X | None`、`TypeAlias`、`Callable`、`Protocol`。
- `from __future__ import annotations` 的作用。
- 给 `models/storage/service/cli` 的公开函数加类型标注。
- 安装 mypy，跑 `python3 -m mypy exp_tracker`。

**复盘（1h）：** 记录 mypy 报错和修法。

**交付：** 类型标注覆盖主要模块；mypy 无 error（或记录例外）。

---

### Day 3 · 2026-11-25 周三

**主任务（3h）：装饰器**

- `functools.wraps`、`timed`、`log_calls`、参数化 `retry`。
- 装饰器叠加顺序。
- 把 `@timed` 用到 `ExperimentService` 的关键方法上。

**复盘（1h）：** 用一句话解释“装饰器是什么”。

**交付：** `utils/decorators.py` + service 上的真实调用。

---

### Day 4 · 2026-11-26 周四

**主任务（3h）：上下文管理器**

- `with`、`__enter__/__exit__`、`contextlib.contextmanager`。
- `atomic_write` 上下文管理器。
- 把 `storage._write_all` 改成 `with atomic_write(...)`。

**复盘（1h）：** 解释 `__exit__` 返回 True/False 的区别。

**交付：** 原子写入由上下文管理器实现；测试确认无 `.tmp` 残留。

---

### Day 5 · 2026-11-27 周五

**主任务（3h）：迭代器/生成器**

- `Iterable/Iterator`、`iter/next/StopIteration`、生成器函数、生成器表达式、`yield from`。
- JSONL 流式读取示例。
- 给 storage 加 `iter_all()`，service 加 `iter_experiments()`，CLI 的 list 用生成器。

**复盘（1h）：** 生成器为什么省内存，什么时候不该用。

**交付：** `iter_all` 真实调用 + 测试。

---

### Day 6 · 2026-11-28 周六

**主任务（3h）：logging + argparse**

- logging 级别、格式、handler、`logger.exception`。
- `--verbose` 控制 DEBUG。
- argparse 子命令：`add/list/find/delete/summary`。
- CLI 用 `argparse` 替换菜单。

**复盘（1h）：** 记录一个 argparse 踩坑。

**交付：** 可用的子命令 CLI + CLI 测试。

---

### Day 7 · 2026-11-29 周日

**主任务（3h）：补漏、重构、W2 自测**

- 跑全部测试 + mypy。
- 按 W2 出口标准逐项自测。
- 补 README、提交、打 `v0.2.0` tag。
- 在 `notes/2026-11-29.md` 写本周总结。

**复盘（1h）：** 周总结定稿 + W3 第一件事。

---

## 4. W2 出口标准

全部满足才算 W2 完成：

- [ ] `Experiment` 是 dataclass，字段有类型标注，`__post_init__` 做校验
- [ ] `Summary` 是 frozen dataclass
- [ ] 公开函数/方法有类型标注，mypy 无 error（例外要记录原因）
- [ ] `@timed` 至少用在两个 service 方法上
- [ ] `atomic_write` 上下文管理器被 storage 真实使用
- [ ] `iter_all()` 生成器被 service/CLI 真实使用
- [ ] logging 替换内部 `print`，`--verbose` 能输出 DEBUG
- [ ] argparse 子命令 `add/list/find/delete/summary` 都能用
- [ ] 测试全绿（至少 34 个）
- [ ] README 更新，包含运行/测试/类型检查命令

---

## 5. 环境说明

当前服务器（W1 已确认）：

| 项目 | 值 |
|---|---|
| CPU | 2 核 |
| 内存 | 1.7 GiB（无 swap） |
| 磁盘 | 40 GB |
| Python | 3.10.12 |
| 依赖 | 运行时只用标准库；mypy 可选 |

注意：

- W2 不装 PyTorch、不跑模型；2C2G 足够。
- mypy 是可选开发依赖，装在项目虚拟环境里，不要装到系统 Python。
- 所有 shell 命令都要看清参数含义；教程里的命令都有注释。

---

## 6. 本周 Git 提交节奏

建议至少 10 次提交，每次只做一件事：

```text
1. fix: 修复 W1 测试导入和 summary 字段
2. refactor: Experiment 改为 dataclass
3. feat: 新增 frozen Summary
4. chore: 给公开接口加类型标注
5. feat: 新增 timed/log_calls 装饰器
6. refactor: storage 使用 atomic_write
7. feat: 新增 iter_all 生成器
8. feat: 用 logging 替换 print
9. feat: 用 argparse 重写 CLI
10. test: 补 CLI/生成器/上下文管理器测试
11. docs: 更新 W2 README
```

提交信息格式不强制，但要做到：**看 log 就知道每一步做了什么**。

---

## 7. 开始之前

```bash
# 进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 先跑参考项目的测试，确认环境可用
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
cd project
python3 -m unittest discover -s tests -v
```

参考项目应该 34 个测试全绿。然后打开 [Day 1](./day1-baseline-dataclass.md)。
