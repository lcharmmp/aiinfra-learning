# 学习进度与里程碑

> 规则：验收看交付物，不看课时；时间不够砍范围，不推日期。
> 每周日更新一次本文件；未达标项直接排进下周主任务。

---

## 一、总里程碑

| 里程碑 | 计划时间 | 状态 | 交付物 |
|---|---|---|---|
| S0 地基完成 | 2026-11-16 — 2026-12-31 | ☐ 进行中 | PyTorch 训练/推理脚本、Linux/Git、Transformer 手推 |
| S1 主项目 v1 冻结 | 2026-12-28 — 2027-01-17 | ☐ 未开始 | vLLM 部署 7B + 压测报告 + FastAPI + Docker |
| S2 算子期 | 约 2.5 个月 | ☐ 未开始 | 手写算子仓库 |
| S3 推理深化期 | 与 S2 部分重叠，约 3 个月 | ☐ 未开始 | 双引擎压测、源码级理解 |
| S4 分布式与开源期 | 约 3 个月 | ☐ 未开始 | 双卡实验、merged PR |
| S5 面试冲刺期 | 约 3 个月 | ☐ 未开始 | 面经清单过关、两个项目深挖 |

---

## 二、S0 六周拆分

| 周次 | 日期 | 主题 | 状态 |
|---|---|---|---|
| W1 | 2026-11-16 — 11-22 | SSH / tmux / Git / Python 类、模块、异常 | ☐ |
| W2 | 2026-11-23 — 11-29 | Python 工程化：迭代器/生成器、装饰器、上下文管理器、dataclass、类型标注、日志、argparse | ◐ 基本完成（argparse 跳过） |
| W3 | 2026-11-30 — 12-06 | Linux 深化 + PyTorch 基础（Tensor/autograd/Dataset/DataLoader） | ☐ 进行中 |
| W4 | 2026-12-07 — 12-13 | PyTorch 训练循环手写 + 小数据集完整训练 | ☐ |
| W5 | 2026-12-14 — 12-20 | Transformer 手写（Attention/MHA/位置编码/LayerNorm/残差） | ☐ |
| W6 | 2026-12-21 — 12-27 | 推理基础（自回归、采样、KV Cache 手算）+ 总复盘 | ☐ |
| 缓冲 | 2026-12-28 — 12-31 | 补漏、补文档、S1 环境预检 | ☐ |

---

## 三、W1 每日进度

### 2026-11-16 周一 · Day 1

- [ ] 跑通 `scripts/check_env.sh`
- [ ] 配置 SSH 免密（或确认当前已是免密）
- [ ] 学会 tmux 新建/分离/重连
- [ ] `git init -b main`（`-b` = `--initial-branch`，指定初始分支名）+ 第一次 commit
- [ ] 按 Day 1 4.7 配置 GitHub SSH，并 `git push -u origin main`
- [ ] 读完 `day1-ssh-tmux-git.md`
- [ ] 写三行复盘

### 2026-11-17 周二 · Day 2

- [ ] 类与对象：`__init__` / `self` / 实例属性 / 方法
- [ ] `__repr__` / `__eq__` / 继承 / 组合 / property
- [ ] Git 分支、合并、回滚、远程仓库
- [ ] 写三行复盘

### 2026-11-18 周三 · Day 3

- [ ] 模块与包、`if __name__ == "__main__"`
- [ ] 绝对导入 vs 相对导入
- [ ] 异常处理、自定义异常、异常链
- [ ] 读懂项目骨架
- [ ] 写三行复盘

### 2026-11-19 周四 · Day 4

- [ ] 实现 `errors.py`
- [ ] 实现 `models.py`
- [ ] 实现 `storage.py`
- [ ] 手动 smoke test 通过
- [ ] 写三行复盘

### 2026-11-20 周五 · Day 5

- [ ] 实现 `service.py`
- [ ] 实现 `cli.py` / `main.py`
- [ ] 编写并跑通 `tests/`
- [ ] 补 README、提交、打 tag
- [ ] 写三行复盘

### 2026-11-21 周六 · Day 6

- [ ] 重构与补测试
- [ ] 按 W1 出口标准逐项自测
- [ ] 周复盘初稿

### 2026-11-22 周日 · Day 7

- [ ] 休息，不推主线
- [ ] W1 周复盘定稿
- [ ] 列出 W2 第一件事

---

## 四、W1 出口标准（全部满足才进 S1 的前置条件）

- [ ] 不看教程，独立写出一个带类、模块拆分、异常处理的 Python 小项目
- [ ] 能解释 `__init__`、`self`、实例属性、类属性、继承、组合
- [ ] 能解释模块、包、`__name__ == "__main__"`、绝对导入与相对导入
- [ ] 能解释 `try/except/else/finally`、自定义异常、`raise ... from ...`
- [ ] 在服务器上独立完成 Git 提交、分支、合并、回滚
- [ ] SSH 免密可用；tmux 断开重连后任务还在

---

## 五、W2 每日进度

### 2026-11-23 周一 · Day 1

- [ ] 修好 W1 测试相对导入
- [ ] 修好 `service.summary()` 的 `best.id`
- [ ] `Experiment` 改成 dataclass
- [ ] `Summary` 使用 frozen dataclass
- [ ] 测试全绿

### 2026-11-24 周二 · Day 2

- [ ] 类型标注基础/容器/`X | None`
- [ ] `Protocol` 描述 store 接口
- [ ] 安装并运行 mypy
- [ ] 主要模块标注完成

### 2026-11-25 周三 · Day 3

- [ ] `timed` / `log_calls` 装饰器
- [ ] `functools.wraps`
- [ ] 参数化 `retry`
- [ ] service 至少两处 `@timed`

### 2026-11-26 周四 · Day 4

- [ ] `with` / `__enter__` / `__exit__`
- [ ] `@contextmanager`
- [ ] `atomic_write`
- [ ] storage 使用 `atomic_write`

### 2026-11-27 周五 · Day 5

- [ ] 生成器函数/表达式/`yield from`
- [ ] JSONL 流式读取
- [ ] `iter_all()` / `iter_experiments()`
- [ ] CLI list 用生成器

### 2026-11-28 周六 · Day 6

- [ ] logging 配置/级别/`logger.exception`
- [ ] `--verbose` 输出 DEBUG
- [ ] argparse 子命令 `add/list/find/delete/summary`
- [ ] CLI 测试

### 2026-11-29 周日 · Day 7

- [ ] 全部测试 + mypy
- [ ] 按 W2 出口标准自测
- [ ] README 更新
- [ ] 打 `v0.2.0` tag
- [ ] 周总结定稿

---

## 六、W2 出口标准

- [ ] `Experiment` 是 dataclass，字段有类型标注，`__post_init__` 做校验
- [ ] `Summary` 是 frozen dataclass
- [ ] 公开函数/方法有类型标注，mypy 无 error（例外记录原因）
- [ ] `@timed` 至少用在两个 service 方法上
- [ ] `atomic_write` 被 storage 真实使用
- [ ] `iter_all()` 被 service/CLI 真实使用
- [ ] logging 替换内部 `print`，`--verbose` 能输出 DEBUG
- [ ] argparse 子命令 `add/list/find/delete/summary` 都能用
- [ ] 测试全绿（至少 34 个）
- [ ] README 更新

---

## 七、W3 每日进度

### 2026-11-30 周一 · Day 1

- [ ] 跑通 `scripts/linux_probe.sh`
- [ ] `ps/top/free` 能定位进程/内存
- [ ] 能解释 RSS/VSZ/page cache/swap/OOM
- [ ] 记录 Linux 操作清单（进程/内存）

### 2026-12-01 周二 · Day 2

- [ ] 能解释 inode/硬链接/软链接
- [ ] 能用 `df/du/find/xargs`
- [ ] 能读懂权限并 `chmod`
- [ ] 跑通 `scripts/disk_report.sh`
- [ ] 能写 `set -euo pipefail` 脚本

### 2026-12-02 周三 · Day 3

- [ ] 安装 CPU 版 PyTorch
- [ ] 能解释 shape/dtype/device/broadcast/matmul
- [ ] 能解释 `view` vs `reshape`
- [ ] 跑通 `examples/day3_tensor_basics.py`

### 2026-12-03 周四 · Day 4

- [ ] 能解释 `requires_grad/backward/.grad`
- [ ] 能解释为什么要 `zero_grad`
- [ ] 能区分 `no_grad`/`detach`
- [ ] 手写线性回归 loss 下降
- [ ] 跑通 `examples/day4_autograd.py`

### 2026-12-04 周五 · Day 5

- [ ] 能写自定义 Dataset
- [ ] 能解释 DataLoader 参数
- [ ] 知道 2C2G 上 `num_workers=0`
- [ ] 跑通 `examples/day5_dataset_dataloader.py`

### 2026-12-05 周六 · Day 6

- [ ] 跑通 `project/train_tiny.py`
- [ ] loss 随 epoch 下降
- [ ] 能解释 forward/loss/backward/step
- [ ] `project/tests` 全绿

### 2026-12-06 周日 · Day 7

- [ ] W3 测试全绿
- [ ] Linux 操作清单自测
- [ ] README 更新
- [ ] 打 `v0.3.0` tag
- [ ] 周总结定稿

---

## 八、W3 出口标准

- [ ] 能解释进程 vs 线程、RSS vs VSZ、page cache、swap、OOM killer
- [ ] 能用 `ps/top/free/df/du/find/grep/chmod/stat` 排查基本问题
- [ ] 能写出带 `set -euo pipefail` 的小 shell 脚本
- [ ] 能解释 Tensor 的 shape/dtype/device/broadcast/matmul
- [ ] 能解释 `requires_grad/backward/.grad/zero_grad/no_grad/detach`
- [ ] 能解释 Dataset/DataLoader 的 `batch_size/shuffle/num_workers`
- [ ] 能在 CPU 上跑通 `project/train_tiny.py`，loss 下降
- [ ] Linux 操作清单完成
- [ ] 测试全绿

---

## 九、每周复盘记录

| 周次 | 计划交付 | 实际交付 | 未达标项 | 下周第一件事 |
|---|---|---|---|---|
| W1 | 环境 + Python 小项目 |  |  |  |
| W2 | 工程化重构 |  |  |  |
| W3 | Linux + PyTorch 基础 |  |  |  |
| W4 | 训练循环 |  |  |  |
| W5 | 手写 Transformer |  |  |  |
| W6 | 推理基础 + 总复盘 |  |  |  |