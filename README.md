# AI Infra 学习仓库

> 主线：LLM 推理 Serving + Triton 算子
> 每天：主任务 3h + 补课复盘 1h；其余时间自行安排

完整计划见 [`ai-infra-learning-plan.md`](./ai-infra-learning-plan.md)。

---

## 当前阶段：S0 地基期 · W3 Linux + PyTorch 基础

| 项目 | 内容 |
|---|---|
| 阶段 | S0 地基期 |
| 周次 | W3（第 3 周 / 共 6 周） |
| 日期 | **2026-11-30（周一）— 2026-12-06（周日）** |
| 本周主线 | Linux 进程/内存/文件系统 + PyTorch Tensor/autograd/Dataset/DataLoader |
| 本周交付 | Linux 操作清单 + CPU 数据加载/训练脚本 |
| 本周教程入口 | [`S0-foundation/W3-linux-pytorch/README.md`](./S0-foundation/W3-linux-pytorch/README.md) |
| 今日任务 | 打开 [`day1-linux-process-memory.md`](./S0-foundation/W3-linux-pytorch/day1-linux-process-memory.md)，从 0. 今日路线开始 |

先跑一次 Linux 自检：

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# bash：用 bash 执行脚本
bash scripts/linux_probe.sh
```

---

## 目录结构

```text
/root/aiinfra/
├── ai-infra-learning-plan.md          # 总学习计划（总纲）
├── README.md                          # 本文件：仓库导航 + 当前阶段
├── PROGRESS.md                        # 里程碑、周进度、出口标准勾选
└── S0-foundation/                     # S0 地基期
    ├── README.md                      # S0 六周总览
    ├── W1-environment-and-python/     # 第 1 周：环境与 Python 基础
    │   ├── README.md
    │   ├── day1-... day7-...
    │   ├── cheatsheets/ examples/ notes/
    │   └── project/                   # W1 实验记录器
    ├── W2-python-engineering/         # 第 2 周：Python 工程化
    │   ├── README.md
    │   ├── day1-... day7-...
    │   ├── cheatsheets/ examples/ notes/
    │   └── project/                   # W2 参考实现
    └── W3-linux-pytorch/              # 第 3 周：Linux + PyTorch 基础（当前）
        ├── README.md                  # W3 周计划
        ├── day1-linux-process-memory.md
        ├── day2-linux-filesystem-script.md
        ├── day3-pytorch-tensor.md
        ├── day4-autograd.md
        ├── day5-dataset-dataloader.md
        ├── day6-cpu-pipeline.md
        ├── day7-buffer-review.md
        ├── cheatsheets/               # Linux / Tensor-autograd / DataLoader
        ├── examples/                  # Tensor/autograd/DataLoader 示例
        ├── scripts/                   # Linux 自检脚本
        ├── notes/                     # 每天一个日期 note（自查 + 笔记）
        └── project/                   # CPU 训练参考项目
```

---

## 怎么用这套材料

1. **先读当天的教程，再动手。** 每天先看“今日路线”和“时间块”，按主任务 3h + 复盘 1h 执行。
2. **参考实现不要直接抄。** W1/W2 的 `project/` 都是完整参考代码；先自己写，卡住 15 分钟再看参考，并把自己的错误记进复盘。
3. **每段代码都自己敲一遍。** 本仓库代码只依赖 Python 标准库，2C2G 服务器可直接跑；不需要装 PyTorch。
4. **每天结束前提交一次 Git。** 即使只改了一行注释，也提交；提交信息写清“做了什么”。
5. **卡住超过 2 天就换方法。** 查文档、看源码、最小复现、提问，不要死磕。

---

## 本周时间表

| 日期 | 星期 | 主任务（3h） | 复盘（1h） | 产出 |
|---|---|---|---|---|
| 11-30 | 周一 | Linux 进程/线程/内存 | 三行复盘 | Linux 自检输出 + 清单 |
| 12-01 | 周二 | Linux 文件系统/权限/脚本 | 三行复盘 | 脚本 + 清单 |
| 12-02 | 周三 | PyTorch 安装 + Tensor | 显存/内存账 | Tensor 示例跑通 |
| 12-03 | 周四 | autograd + 计算图 | 三行复盘 | 手写线性回归 |
| 12-04 | 周五 | Dataset/DataLoader | 三行复盘 | 自定义 Dataset |
| 12-05 | 周六 | CPU 数据加载 + 训练循环 | 三行复盘 | train_tiny.py 跑通 |
| 12-06 | 周日 | 补漏、W3 自测、周总结 | 周总结定稿 | v0.3.0 tag + 复盘 |

---

## 学习原则

- 同一时间只推进一个主线阶段。
- 时间不够时砍范围，不推日期。
- 验收看交付物，不看课时。
- 所有代码和实验结果进 Git；数字必须可复现。
- 连续两天卡同一问题，第三天必须换方法。

---

## 文档约定（现行与后续都遵守）

- **每条 shell 命令都要在注释里拆开解释参数/选项**，不能只写“创建/提交/查看”这种结论。
- 命令里出现的缩写、短选项、长选项、路径、重定向符、通配符，都要说明含义。
- 示例：

  ```bash
  # git init：在当前目录创建 Git 仓库（生成 .git/）
  # -b main：-b 是 --initial-branch 的缩写，指定初始分支名为 main
  #          旧版 Git 没有 -b，改用 git init && git branch -m main
  git init -b main
  ```

- 不确定的参数先查 `man <命令>` 或 `<命令> --help`，再写进教程。
