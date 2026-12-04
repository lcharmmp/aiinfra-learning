# S0 地基期（2026-11-16 — 2026-12-31）

> 目标：把“会写一点 Python”变成“能独立写工程代码、能跑 PyTorch、能手画 Transformer”。
> 本阶段不碰 C、不碰 CUDA。

---

## 阶段目标

- Python 能写工程代码，不只会写零散脚本。
- Linux/Git 在自己的服务器上独立操作。
- PyTorch 能独立写训练和推理循环。
- Transformer 结构能白板画出、能手算关键维度。
- 本阶段不碰 C、不碰 CUDA。

## 六周安排

| 周次 | 日期 | 主任务 | 产出 |
|---|---|---|---|
| W1 | 11-16 — 11-22 | 服务器环境、Python 类/模块/异常 | 带类、模块拆分的 Python 小项目 |
| W2 | 11-23 — 11-29 | 迭代器/生成器、装饰器、上下文管理器、dataclass、类型标注、日志、argparse | 重构后仓库，每个用法至少一处真实调用 |
| W3 | 11-30 — 12-06 | Linux 进程/内存/文件系统；PyTorch Tensor/autograd/Dataset/DataLoader | Linux 操作清单；CPU 数据加载脚本 |
| W4 | 12-07 — 12-13 | PyTorch 训练循环：模型、损失、优化器、保存/加载、训练验证划分 | 可复现训练脚本 + 日志 |
| W5 | 12-14 — 12-20 | Transformer：Attention、MHA、位置编码、LayerNorm、残差 | 手写 Transformer + 维度手算笔记 |
| W6 | 12-21 — 12-27 | 自回归生成、温度/Top-k/Top-p、KV Cache 概念与手算 | 生成脚本；KV Cache 手算题 |
| 缓冲 | 12-28 — 12-31 | 补漏、补文档、S1 环境预检 | 更新后的仓库与复盘 |

## 每日安排

| 时段 | 时长 | 内容 |
|---|---|---|
| 主任务 | 3 小时 | 当前阶段项目/实验，只推进一个主线任务 |
| 补课与复盘 | 1 小时 | 当天遇到的概念即时补、写复盘、整理次日清单 |

每周 5 天推进 + 1 天补漏/重跑 + 1 天休息。

## 算力规则

| 设备 | 用途 | 禁止 |
|---|---|---|
| 2 核 2G 远程 Linux 服务器 | 写代码、Git、SSH、Linux 练习、CPU 调通小模型逻辑 | 不跑 7B，不做 CPU 量化推理 |
| 学校 4090 24GB（单次 3 小时） | Triton/CUDA 算子、vLLM 部署 7B、压测、量化、小模型训练 | 不在开机后现装环境、现想实验 |
| AutoDL（后段按需） | 双卡 DDP/FSDP、张量并行 | S0-S1 不租 |

## 出口标准

- [ ] 不看教程，独立写出 PyTorch 训练 + 推理脚本并跑通
- [ ] 白板画 Transformer 并讲清每个模块输入输出维度
- [ ] 在服务器上独立完成 Git 提交、分支、回滚、SSH 免密
- [ ] 能解释生成器、装饰器、上下文管理器，并各举一处自己代码里的用法
- [ ] 手算一题 KV Cache 显存占用，结果正确

---

## 本阶段目录

- [W1：环境与 Python 基础](./W1-environment-and-python/README.md)
- [W2：Python 工程化](./W2-python-engineering/README.md)
- [W3：Linux + PyTorch 基础](./W3-linux-pytorch/README.md) ← 当前