# S0 · W3：Linux 深化 + PyTorch 基础

> 日期：**2026-11-30（周一）— 2026-12-06（周日）**
> 主线：Linux 进程/内存/文件系统 + PyTorch Tensor/autograd/Dataset/DataLoader
> 交付：一份 Linux 操作清单 + 一个能在 CPU 上跑通的数据加载/训练脚本
> 每天：主任务 3h + 补课复盘 1h；其余时间自行安排

---

## 0. 本周先看这张图

```text
┌─────────────────────────────────────────────────────────────┐
│  W3 主线：把“会写 Python”接到“能跑 PyTorch + 能排查 Linux”   │
│                                                             │
│  Day 1  Linux 进程/线程/内存                                 │
│  Day 2  Linux 文件系统/权限/脚本                             │
│  Day 3  PyTorch 安装 + Tensor 基础                           │
│  Day 4  autograd + 计算图                                    │
│  Day 5  Dataset / DataLoader                                 │
│  Day 6  CPU 数据加载 + 极小训练循环                          │
│  Day 7  补漏、W3 自测、周总结                                │
└─────────────────────────────────────────────────────────────┘
```

本周不训练大模型，也不碰 GPU。目标是把 PyTorch 的最小闭环跑通：

```text
数据 -> Dataset -> DataLoader -> batch
     -> forward -> loss -> backward -> optimizer.step
     -> train()/eval()/no_grad()
```

---

## 1. 每日时间块

| 时段 | 时长 | 做什么 | 注意 |
|---|---|---|---|
| 主任务 | 3h | 当天教程 + 跑命令/脚本/示例 | 只推进当天一个主题 |
| 补课复盘 | 1h | 查漏、写三行、列明天第一件事 | 当天概念当天写进代码 |

建议节奏：

```text
09:00 - 12:00  主任务（中间休息 10 分钟）
21:00 - 22:00  补课与复盘
```

> 3 小时是主任务上限，不是底线。课多时优先保主任务 3h，复盘可压缩。

---

## 2. 本周文件地图

| 文件/目录 | 用途 | 什么时候看 |
|---|---|---|
| [`day1-linux-process-memory.md`](./day1-linux-process-memory.md) | 周一：进程/线程/内存 | 11-30 |
| [`day2-linux-filesystem-script.md`](./day2-linux-filesystem-script.md) | 周二：文件系统/权限/脚本 | 12-01 |
| [`day3-pytorch-tensor.md`](./day3-pytorch-tensor.md) | 周三：安装 + Tensor | 12-02 |
| [`day4-autograd.md`](./day4-autograd.md) | 周四：autograd | 12-03 |
| [`day5-dataset-dataloader.md`](./day5-dataset-dataloader.md) | 周五：Dataset/DataLoader | 12-04 |
| [`day6-cpu-pipeline.md`](./day6-cpu-pipeline.md) | 周六：CPU 训练闭环 | 12-05 |
| [`day7-buffer-review.md`](./day7-buffer-review.md) | 周日：补漏、自测、周总结 | 12-06 |
| [`scripts/linux_probe.sh`](./scripts/linux_probe.sh) | Linux 自检脚本 | Day 1 |
| [`examples/`](./examples/) | Tensor/autograd/DataLoader 示例 | Day 3-5 |
| [`project/`](./project/) | W3 参考项目（CPU 训练） | Day 6 |
| [`cheatsheets/`](./cheatsheets/) | Linux / Tensor-autograd / DataLoader 速查 | 随时查 |
| [`notes/2026-11-30.md`](./notes/2026-11-30.md) — [`notes/2026-12-06.md`](./notes/2026-12-06.md) | 每天一个日期 note：自查 + 待填笔记 | 每天结束前 |

> **复盘问答**：每天教程末尾都有「复盘问答」，回答当天自查项和常见卡点里容易追问的问题。先自己答，再看解析。

---

## 3. 本周每日安排

### Day 1 · 2026-11-30 周一

**主任务（3h）：Linux 进程/线程/内存**

- `ps` / `top` / `pstree` / `/proc` 看进程与线程。
- RSS vs VSZ、page cache、swap、OOM killer。
- load average、CPU 核数、`nice/renice`、信号。
- 跑 `scripts/linux_probe.sh`，把输出记进 note。

**交付：** Linux 操作清单（进程/内存部分）。

---

### Day 2 · 2026-12-01 周二

**主任务（3h）：Linux 文件系统/权限/脚本**

- inode、硬链接 vs 软链接、`df/du`、`find/xargs`、`tar`。
- 权限数字、`chmod/chown`、`stat`。
- shell 脚本：shebang、`set -euo pipefail`、变量/引号、循环、`trap`。
- 完成 `cheatsheets/linux-ops.md` 的操作清单。

**交付：** Linux 操作清单（文件系统/脚本部分）。

---

### Day 3 · 2026-12-02 周三

**主任务（3h）：PyTorch 安装 + Tensor**

- 创建 venv，安装 CPU 版 PyTorch。
- Tensor 创建、shape/dtype/device、索引、广播、matmul、reshape/view、cat/stack。
- 跑 `examples/day3_tensor_basics.py`。

**交付：** 能解释 shape/dtype/broadcast/matmul。

---

### Day 4 · 2026-12-03 周四

**主任务（3h）：autograd**

- `requires_grad`、计算图、`backward`、`.grad`。
- 梯度累加、`zero_grad`、`no_grad`、`detach`。
- 手写线性回归梯度下降。
- 跑 `examples/day4_autograd.py`。

**交付：** 能解释为什么每步要清梯度。

---

### Day 5 · 2026-12-04 周五

**主任务（3h）：Dataset/DataLoader**

- `Dataset` 的 `__len__/__getitem__`。
- `TensorDataset`、`DataLoader` 的 `batch_size/shuffle/num_workers`。
- 自定义 Dataset、batch shape。
- 跑 `examples/day5_dataset_dataloader.py`。

**交付：** 能解释 DataLoader 每个参数。

---

### Day 6 · 2026-12-05 周六

**主任务（3h）：CPU 数据加载 + 极小训练循环**

- 用 `toy_data.py` 生成离线数据。
- train/val 划分，DataLoader。
- `Linear(2,2)` + CrossEntropy + SGD。
- `train()/eval()/no_grad()`，保存 `state_dict`。
- 跑 `project/train_tiny.py` 和测试。

**交付：** CPU 训练脚本 + loss/accuracy 曲线。

---

### Day 7 · 2026-12-06 周日

**主任务（3h）：补漏、W3 自测、周总结**

- 跑 `project/tests`。
- 按 W3 出口标准逐项自测。
- 补 Linux 操作清单、README。
- 打 `v0.3.0` tag。
- 在 `notes/2026-12-06.md` 写本周总结。

---

## 4. W3 出口标准

- [ ] 能解释进程 vs 线程、RSS vs VSZ、page cache、swap、OOM killer
- [ ] 能用 `ps/top/free/df/du/find/grep/chmod/stat` 排查基本问题
- [ ] 能写出带 `set -euo pipefail` 的小 shell 脚本
- [ ] 能解释 Tensor 的 shape/dtype/device/broadcast/matmul
- [ ] 能解释 `requires_grad/backward/.grad/zero_grad/no_grad/detach`
- [ ] 能解释 Dataset/DataLoader 的 `batch_size/shuffle/num_workers`
- [ ] 能在 CPU 上跑通 `project/train_tiny.py`，loss 下降
- [ ] Linux 操作清单完成
- [ ] 测试全绿（`project/tests`）

---

## 5. 环境说明

当前服务器：

| 项目 | 值 |
|---|---|
| CPU | 2 核 |
| 内存 | 1.7 GiB |
| swap | 4 GiB（已启用） |
| 磁盘 | 40 GB，可用约 26 GB |
| Python | 3.10.12 |
| PyTorch | CPU 版（W3 安装） |

注意：

- W3 只装 CPU 版 PyTorch；不要装默认 CUDA 包（体积大、用不上）。
- 2C2G 上 PyTorch import 会占几百 MB；swap 已开，但要避免同时跑多个重进程。
- `num_workers=0`，不要开多进程 DataLoader，否则内存翻倍。
- 不下载数据集；用 `toy_data.py` 的合成数据。

---

## 6. 开始之前

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# 跑 Linux 自检
bash scripts/linux_probe.sh
```

然后打开 [Day 1](./day1-linux-process-memory.md)。
