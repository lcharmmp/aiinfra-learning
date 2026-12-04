# Day 7 · 补漏、W3 自测、周总结

> 阶段：S0 地基期 · W3 第 7 天
> 日期：2026-12-06（周日）
> 今日交付：W3 自测表 + Linux 操作清单 + `v0.3.0` tag + 周总结

> 今天不新增功能。只做三件事：跑、查、讲清。

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:20 | 跑 W3 测试 + 训练脚本 | 基线结果 |
| 0:20 - 1:20 | 按 Linux 操作清单逐项自测 | 清单打勾 |
| 1:20 - 2:00 | 按 W3 出口标准自测 | 自测表 |
| 2:00 - 2:40 | 补 README/笔记 | 可复现 |
| 2:40 - 3:00 | 提交、打 tag | `v0.3.0` |
| 3:00 - 4:00 | 周总结 + 复盘问答 | 定稿 |

---

## 1. 先跑基线

```bash
# 进入 W3 项目
cd /root/aiinfra/S0-foundation/W3-linux-pytorch/project

# 确认虚拟环境已激活
# 如果没有：source .venv/bin/activate

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v

# 训练脚本
python3 train_tiny.py
```

如果 loss 不降，先回 Day 6 的排查清单。

---

## 2. Linux 操作清单自测

打开 `cheatsheets/linux-ops.md`，逐项打勾：

- [ ] `ps aux` / `top` 找进程
- [ ] `free -h` 解释 available/buff-cache/swap
- [ ] `df -h` / `du -sh` 查磁盘
- [ ] `df` 和 `du` 对不上的原因
- [ ] `find` + `xargs -0`
- [ ] 硬链接/软链接
- [ ] `ls -l` 权限 + `chmod`
- [ ] `set -euo pipefail`
- [ ] `trap` 清理
- [ ] 信号 `TERM` vs `KILL`

能用自己的话讲清，才算过；只背命令名不算。

---

## 3. W3 出口标准自测

逐项打勾，并写证据：

- [ ] 能解释进程 vs 线程、RSS vs VSZ、page cache、swap、OOM killer
  - 证据：
- [ ] 能用 `ps/top/free/df/du/find/grep/chmod/stat` 排查基本问题
  - 证据：
- [ ] 能写出带 `set -euo pipefail` 的小 shell 脚本
  - 证据：
- [ ] 能解释 Tensor 的 shape/dtype/device/broadcast/matmul
  - 证据：
- [ ] 能解释 `requires_grad/backward/.grad/zero_grad/no_grad/detach`
  - 证据：
- [ ] 能解释 Dataset/DataLoader 的 `batch_size/shuffle/num_workers`
  - 证据：
- [ ] 能在 CPU 上跑通 `project/train_tiny.py`，loss 下降
  - 证据：
- [ ] Linux 操作清单完成
  - 证据：
- [ ] 测试全绿
  - 证据：

---

## 4. 补 README / 提交 / tag

W3 项目 README 至少包含：

- 安装 CPU PyTorch 的命令（带参数解释）
- 运行 `toy_data.py` / `tensor_ops.py` / `autograd_demo.py` / `dataset_demo.py` / `train_tiny.py`
- 测试命令
- 关键概念（requires_grad/zero_grad/no_grad/DataLoader）
- 2C2G 限制（num_workers=0、小 batch）

提交：

```bash
# git add：暂存 W3 目录
git add S0-foundation/W3-linux-pytorch

# git commit：提交
# -m：提交说明
git commit -m "docs: finalize W3 Linux/PyTorch basics"

# git tag：创建附注标签
# -a：annotated；v0.3.0：标签名；-m：标签说明
git tag -a v0.3.0 -m "W3 linux and pytorch basics"

# 查看标签
git tag
```

---

## 5. 周总结

打开 `notes/2026-12-06.md`，在“待我填写的笔记”里写四行：

```text
本周完成：
没达标：
最大卡点：
W4 第一件事：
```

要求：

- 每行有证据/文件/命令。
- 不写“很忙”“学了很多”。
- 只保留 1-3 个 W4 重点。

---

## 6. 明日预告（W4）

W4 进入 PyTorch 训练循环完整版：

- 模型、损失、优化器、保存/加载
- 训练/验证划分
- 小数据集完整训练
- 训练日志、可复现实验
- 为 W5 手写 Transformer 做准备

W3 的 `train_tiny.py` 是 W4 的起点；W4 会把它扩展成更完整的训练脚本。

---

## 7. 复盘问答

> 这些问题来自 W3 收尾。先自己答，再看解析。

### Q1. W3 没做完，能不能进 W4？

可以，但按影响面分：

| 缺口 | 处理 |
|---|---|
| Tensor/autograd/DataLoader 基础 | 先补 1-2 天 |
| Linux 操作清单没打勾 | 带着走，W4 用到再补 |
| PyTorch 安装/CPU 环境问题 | 必须先解决，否则 W4 跑不了 |
| 训练 loss 不降 | 先排查，不要带进 W4 |

W4 是训练循环，依赖 W3 的 Tensor/autograd/DataLoader；三者至少能跑通 toy 示例。

### Q2. Linux 命令这么多，要背吗？

不要背。记住“遇到问题查哪一类”：

- 进程/CPU：`ps/top/pstree`
- 内存：`free/vmstat//proc/meminfo`
- 磁盘：`df/du/find`
- 权限：`ls -l/chmod/chown/stat`
- 网络：`ss/curl/ping`
- 日志：`journalctl/dmesg`

把 `cheatsheets/linux-ops.md` 当索引；用多了自然记住。

### Q3. PyTorch 安装失败/太慢怎么办？

- 确认用的是 CPU 索引：`--index-url https://download.pytorch.org/whl/cpu`。
- 不要装默认 CUDA 包。
- 网络慢可以换镜像/重试；不要在 2C2G 上装 CUDA 版。
- 磁盘不够先清理 `.venv`/缓存。
- 安装后 `python3 -c "import torch; print(torch.__version__)"` 验证。

### Q4. CPU 和 GPU 的代码差别大吗？

核心 API 一样，差别在：

- `.to(device)` 把模型/张量搬到 GPU。
- `pin_memory=True`、`non_blocking=True` 优化传输。
- 显存管理（batch size、AMP、gradient checkpointing）。
- CUDA 错误排查。

W3 先写 device-agnostic 的代码；S1 上 4090 再改设备。

### Q5. autograd 报错怎么定位？

先看报错关键词：

- `element 0 of tensors does not require grad`：输入没 `requires_grad` 或图断了。
- `grad can be implicitly created only for scalar outputs`：非标量 `backward` 要传 gradient。
- `Trying to backward through the graph a second time`：图已释放；需要 `retain_graph=True` 或重新 forward。
- `a leaf Variable that requires grad is being used in an in-place operation`：不要对叶子张量原地改。

然后最小复现：用一个小张量重现，再修。

### Q6. DataLoader 把内存吃满怎么办？

- `num_workers=0`。
- 减小 `batch_size`。
- 不要在 `__getitem__` 里缓存大对象。
- 用生成器/流式 Dataset（`IterableDataset`）。
- 2C2G 上不要同时开多个训练进程。

### Q7. W3 的 Linux 部分对 AI Infra 有什么用？

后面会大量用到：

- 4090 上跑训练/压测：`ps/top/free` 看资源，`kill` 结束卡死进程。
- 日志排查：`tail -f`、`grep`、`journalctl`。
- 磁盘/模型权重：`df/du`、`find`、`tar`。
- 脚本化实验：`set -euo pipefail`、`trap`、退出码。
- Docker/服务端口：`ss -ltnp`。

这些不是“运维课”，是日常开发的基本功。

### Q8. 下一周最重要的一件事是什么？

把 `train_tiny.py` 扩展成**可复现的训练脚本**：

- 固定 seed
- 训练/验证 loss + accuracy 日志
- 保存/加载 checkpoint
- 能解释每个超参数

不要急着上 Transformer；先把训练闭环写稳。W5 手写 Transformer 时，训练脚本直接复用。
