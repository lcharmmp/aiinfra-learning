# Day 7 · 补漏、重构、W2 自测、周总结

> 阶段：S0 地基期 · W2 第 7 天
> 日期：2026-11-29（周日）
> 今日交付：测试全绿 + mypy 通过 + README 更新 + `v0.2.0` tag + 周总结

> 今天不新增功能。只做三件事：跑、查、讲清。

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:20 | 跑全部测试 + mypy | 基线结果 |
| 0:20 - 1:20 | 按重构清单逐项检查 | 更干净的代码 |
| 1:20 - 2:00 | 补测试/补 README | 可复现 |
| 2:00 - 2:40 | 按 W2 出口标准自测 | 自测表 |
| 2:40 - 3:00 | 提交、打 tag | `v0.2.0` |
| 3:00 - 4:00 | 周总结 + 复盘问答 | 定稿 |

---

## 1. 先跑基线

```bash
# 回到 W2 项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v

# 类型检查
# -m mypy：运行 mypy 模块；exp_tracker：检查这个包
python3 -m mypy exp_tracker

# 语法检查
# -m compileall：递归编译 .py 检查语法
# -q：quiet，只输出错误
python3 -m compileall -q exp_tracker main.py
```

如果测试没全绿，先修测试，不要开始重构。

---

## 2. 重构清单

### 2.1 dataclass

- [ ] `Experiment` 用 `@dataclass(eq=False)`，字段有类型标注
- [ ] `experiment_id` / `created_at` 用 `field(default_factory=...)`
- [ ] `__post_init__` 做转换/校验
- [ ] `__eq__` 按 `experiment_id`
- [ ] `to_dict` 用 `asdict`
- [ ] `Summary` 用 `@dataclass(frozen=True)`，`models` 是 tuple

### 2.2 类型标注

- [ ] `models/storage/service/cli` 公开函数都有参数和返回类型
- [ ] 可选值用 `X | None`，调用方判空
- [ ] store 用 `Protocol`，service 只依赖接口
- [ ] `from __future__ import annotations` 在每个模块
- [ ] mypy 无 error（例外记录原因）

### 2.3 装饰器

- [ ] `utils/decorators.py` 有 `timed` / `log_calls`
- [ ] `timed` 用 `functools.wraps`
- [ ] `@timed` 至少用在两个 service 方法
- [ ] 没有用装饰器吞异常

### 2.4 上下文管理器

- [ ] `utils/context.py` 的 `atomic_write` 用 `@contextmanager`
- [ ] storage `_write_all` 用 `with atomic_write(...)`
- [ ] 写入失败会清理 `.tmp`
- [ ] `__exit__`/异常处理没有吞异常

### 2.5 生成器

- [ ] storage 有 `iter_all()`
- [ ] service 有 `iter_experiments()`
- [ ] CLI list 用生成器
- [ ] 测试覆盖 `next`/`StopIteration`
- [ ] 文档说明 `iter_all` 不是磁盘流式

### 2.6 logging

- [ ] 内部状态用 `logger`，不是 `print`
- [ ] `logger.exception` 记录未预期异常
- [ ] `--verbose` 切到 DEBUG
- [ ] 默认级别不刷屏
- [ ] 没有把密钥/大对象写进日志

### 2.7 argparse

- [ ] `add/list/find/delete/summary` 都能用
- [ ] 全局参数在子命令前
- [ ] `type=int/float/Path` 正确
- [ ] 退出码 0/1/2 有区分
- [ ] CLI 测试覆盖成功和业务错误

---

## 3. W2 出口标准自测

逐项打勾，并写证据：

- [ ] `Experiment` 是 dataclass，字段有类型标注，`__post_init__` 做校验
  - 证据：
- [ ] `Summary` 是 frozen dataclass
  - 证据：
- [ ] 公开函数/方法有类型标注，mypy 无 error（例外记录原因）
  - 证据：
- [ ] `@timed` 至少用在两个 service 方法上
  - 证据：
- [ ] `atomic_write` 上下文管理器被 storage 真实使用
  - 证据：
- [ ] `iter_all()` 生成器被 service/CLI 真实使用
  - 证据：
- [ ] logging 替换内部 `print`，`--verbose` 能输出 DEBUG
  - 证据：
- [ ] argparse 子命令 `add/list/find/delete/summary` 都能用
  - 证据：
- [ ] 测试全绿（至少 34 个）
  - 证据：
- [ ] README 更新，包含运行/测试/类型检查命令
  - 证据：

> “证据”可以是测试输出、mypy 输出、一条 CLI 命令、一个 commit hash、一段代码位置。

---

## 4. 补 README / 提交 / tag

README 至少包含：

- W1 → W2 改了什么
- 架构图/依赖方向
- 运行命令（带参数解释）
- 测试命令
- mypy 命令
- 设计说明（为什么 dataclass/Protocol/生成器/上下文管理器）
- 常见问题

提交：

```bash
# git add：暂存所有改动（会遵守 .gitignore）
git add .

# git commit：提交
# -m：提交说明
git commit -m "docs: finalize W2 refactor and add README"

# git tag：创建附注标签
# -a：annotated；v0.2.0：标签名；-m：标签说明
git tag -a v0.2.0 -m "W2 python engineering refactor"

# 查看标签
git tag
```

推送到远程（如果已配置）：

```bash
# git push：推送
# origin：远程名；v0.2.0：标签名
git push origin v0.2.0
```

---

## 5. 周总结

打开 `notes/2026-11-29.md`，在“待我填写的笔记”里写四行：

```text
本周完成：
没达标：
最大卡点：
W3 第一件事：
```

要求：

- 每行有证据/具体文件/命令。
- 不写“很忙”“学了很多”。
- 只保留 1-3 个 W3 重点。

---

## 6. 明日预告（W3）

W3 进入 Linux 深化 + PyTorch 基础：

- Linux 进程/线程/内存/文件系统
- PyTorch Tensor、autograd、Dataset/DataLoader
- 在 2C2G 上写 CPU 数据加载脚本
- 为 W4 训练循环做准备

W2 的项目不丢；W3 会继续用它做“实验记录”的练习。

---

## 7. 复盘问答

> 这些问题来自 W2 收尾。先自己答，再看解析。

### Q1. W2 没做完，能不能进 W3？

可以，但按影响面分：

| 缺口 | 处理 |
|---|---|
| dataclass/类型标注/异常/Git 影响后续 | 先补 1-2 天 |
| mypy strict 没全绿 | 带着走，W3 继续修 |
| argparse 细节/生成器高级用法 | 带着走 |
| 测试数量不够 | 至少保住核心测试，再进 W3 |

W3 是 PyTorch 基础，和 W2 的工程化是两条线；W2 的代码结构能支撑 W3 的练习即可。

### Q2. dataclass 和普通类到底怎么选？

- 主要是数据容器、字段固定、需要 `repr/eq/init`：dataclass。
- 需要复杂继承、自定义 `__init__` 逻辑、运行时元编程：普通类。
- 只是临时传参：dict/TypedDict。
- 需要不可变值对象：`@dataclass(frozen=True)`。

W2 的 `Experiment`/`Summary` 是典型数据容器，dataclass 合适。

### Q3. 什么时候用 Protocol，什么时候用 ABC？

- 只需要“接口形状”，不关心继承：Protocol。
- 需要共享实现/模板方法：ABC。
- 需要运行时 `isinstance` 检查：ABC 或 `@runtime_checkable` Protocol。

W2 的 store 用 Protocol，因为 service 只调用几个方法，不需要继承。

### Q4. mypy 的 `--strict` 一定要全绿吗？

不是 W2 的硬性要求。顺序：

1. 普通模式无 error。
2. 逐模块 `--strict`。
3. 第三方无类型库用 `--ignore-missing-imports` 或 `types-*`。

`--strict` 是长期目标；不要为了全绿到处 `# type: ignore`，那等于关闭检查。

### Q5. 生成器和列表怎么选？

- 数据大/流式/只遍历一次：生成器。
- 需要 `len()`/下标/多次遍历：列表。
- 数据小：列表更简单。

W2 的 `iter_all` 适合 CLI 逐条输出；`summary` 需要多次遍历，用 `list_all`。

### Q6. 上下文管理器和 `try/finally` 怎么选？

- 一次性清理：`try/finally`。
- 可复用资源生命周期：上下文管理器。
- 需要忽略特定异常：`contextlib.suppress`。

W2 的 `atomic_write` 是可复用资源管理，适合上下文管理器。

### Q7. 为什么 argparse 的全局参数不能写在子命令后面？

argparse 的子解析器只认识自己定义的参数；全局参数定义在父解析器。`python3 main.py list --verbose` 会让 `list` 解析器看到不认识的 `--verbose`。

两种修法：

- 约定全局参数写在子命令前（W2 采用）。
- 用 `parents=[common_parser]` 把全局参数复制到每个子解析器。

### Q8. W2 之后，项目还缺什么工程化能力？

W2 是“工程化入门”，还缺：

- 打包（`pyproject.toml`、可安装 CLI）
- CI（GitHub Actions 跑测试/mypy）
- 更完整的测试（覆盖率、参数化）
- 配置管理（环境变量/配置文件）
- 并发/文件锁/数据库
- 结构化日志/监控

这些不急着现在补；W3-W5 会在需要时接触。先把“分层、类型、测试、日志、CLI”用熟。
