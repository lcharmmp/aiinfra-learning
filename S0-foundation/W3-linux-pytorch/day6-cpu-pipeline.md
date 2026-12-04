# Day 6 · CPU 数据加载 + 极小训练循环

> 阶段：S0 地基期 · W3 第 6 天
> 日期：2026-12-05（周六）
> 今日交付：在 CPU 上跑通 `project/train_tiny.py`，loss 下降；测试全绿

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾 Dataset/DataLoader | 口述 batch 流程 |
| 0:15 - 0:50 | 读 `toy_data.py` / 划分 train/val | 理解数据形状 |
| 0:50 - 1:50 | 训练循环逐步实现 | forward/loss/backward/step |
| 1:50 - 2:30 | 评估 + train/eval/no_grad | 准确率 |
| 2:30 - 2:50 | 跑脚本/测试 | 全绿 |
| 2:50 - 3:00 | 记录结果/提交 | 今日复盘 |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. 项目流程

```text
toy_data.make_classification
        │
        ▼
TensorDataset(features, labels)
        │
        ├── randperm + Subset -> train_dataset / val_dataset
        │
        ▼
DataLoader(batch_size=32, shuffle=True/False)
        │
        ▼
for batch in train_loader:
    forward -> loss -> backward -> optimizer.step
        │
        ▼
evaluate(val_loader) -> accuracy
```

对应文件：

| 文件 | 作用 |
|---|---|
| `toy_data.py` | 合成二维二分类数据 |
| `train_tiny.py` | DataLoader、训练/评估、保存 state_dict |
| `tests/test_pipeline.py` | 形状/梯度/一步训练测试 |

---

## 2. 数据

```python
features, labels = make_classification(
    n_samples=512,
    noise=0.2,
    seed=0,
)
```

- `features`: `[512, 2]`，float32
- `labels`: `[512]`，int64，0/1

两个类别中心分别在 `(-1,-1)` 和 `(1,1)`，噪声 0.2；线性模型足够分开。

---

## 3. 训练/验证划分

```python
dataset = TensorDataset(features, labels)

generator = torch.Generator().manual_seed(seed)
indices = torch.randperm(len(dataset), generator=generator).tolist()

n_train = int(len(dataset) * 0.8)
train_dataset = Subset(dataset, indices[:n_train])
val_dataset = Subset(dataset, indices[n_train:])
```

要点：

- `torch.randperm(n)`：生成 0..n-1 的随机排列；`-` 固定 seed 可复现。
- `Subset(dataset, indices)`：按索引取子集，不复制数据。
- 80/20 划分是玩具设置；真实数据要按类别分层/时间划分。

---

## 4. 训练循环

```python
def train_one_epoch(model, loader, loss_fn, optimizer):
    model.train()
    total_loss = 0.0
    total_samples = 0

    for features, labels in loader:
        optimizer.zero_grad()          # 1. 清梯度
        logits = model(features)       # 2. forward
        loss = loss_fn(logits, labels) # 3. loss
        loss.backward()                # 4. backward
        optimizer.step()               # 5. 更新参数

        total_loss += loss.item() * features.size(0)
        total_samples += features.size(0)

    return total_loss / total_samples
```

顺序不能乱：

1. `zero_grad` 必须在 `backward` 前，否则累加旧梯度。
2. `backward` 必须在 `step` 前，否则没有梯度可更新。
3. `loss.item()` 取 Python 标量，避免把计算图带出循环。

---

## 5. 评估

```python
@torch.no_grad()
def evaluate(model, loader):
    model.eval()
    correct = 0
    total = 0

    for features, labels in loader:
        logits = model(features)
        predictions = logits.argmax(dim=1)
        correct += (predictions == labels).sum().item()
        total += labels.size(0)

    return correct / total
```

- `@torch.no_grad()`：不建图，省内存。
- `model.eval()`：关闭 dropout/固定 batchnorm；这个小模型没有，但养成习惯。
- `argmax(dim=1)`：在类别维取最大分数的下标。

---

## 6. 运行

```bash
# cd：进入项目
cd /root/aiinfra/S0-foundation/W3-linux-pytorch/project

# 确认虚拟环境已激活（命令行前有 .venv）
# 如果没有：source .venv/bin/activate

# 运行训练
python3 train_tiny.py
```

预期输出：

```text
epoch 01 | loss=0.6xxx | val_acc=0.8xx
...
epoch 20 | loss=0.1xxx | val_acc=0.9xx
saved tiny_model.pt
```

具体数字会有差异，趋势应是 loss 下降、accuracy 上升。

如果 loss 不降：

- 学习率太大/太小。
- 数据/标签没对齐。
- 忘记 `zero_grad`。
- 模型输出/标签维度错。

---

## 7. 测试

```bash
# -m unittest：运行标准库测试框架
# discover：自动发现测试
# -s tests：从 tests/ 目录开始
# -v：verbose，输出每个用例
python3 -m unittest discover -s tests -v
```

测试覆盖：

- 数据 shape/dtype/seed 可复现
- DataLoader batch 数/最后一批大小
- `x^2` 在 x=2 的梯度 = 4
- 一步训练后参数变化
- 一个 epoch 的 loss/accuracy 在合法范围

---

## 8. 提交

```bash
# git add：暂存 W3 项目
git add S0-foundation/W3-linux-pytorch

# git commit：提交
# -m：提交说明
git commit -m "feat: add W3 CPU training pipeline"
```

注意 `.gitignore` 已忽略 `.venv/`、`*.pt`、`__pycache__/`。

---

## 9. 明日预告

Day 7 收尾：

- 跑 W3 全部测试
- 按 W3 出口标准自测
- 补 Linux 操作清单
- 打 `v0.3.0` tag
- 写周总结

---

## 10. 复盘问答

> 这些问题来自训练闭环。先自己答，再看解析。

### Q1. loss 不下降，怎么排查？

按顺序：

1. 数据/标签是否对齐：打印 `features[:5]`、`labels[:5]`，确认标签 0/1。
2. 是否 `zero_grad`：不清梯度会累加。
3. 学习率：0.1 对玩具数据合适；太大发散，太小不降。
4. 模型输出维度：`Linear(2,2)` 输出 `[batch,2]`，`CrossEntropyLoss` 要 `[batch]` 标签。
5. 是否 `model.train()`/`model.eval()` 混用。
6. loss 是否 `nan`：梯度爆炸/学习率过大。

### Q2. 训练集准确率很高，验证集低，怎么办？

先确认是否真的过拟合：

- 训练集/验证集是否同分布。
- 验证集是否太小。
- 模型是否太复杂（W3 的线性模型很难过拟合二维数据）。

真实场景的处理：正则化、早停、更多数据、数据增强、简化模型。

### Q3. 为什么要固定随机种子？

训练涉及：

- 参数初始化
- 数据打乱
- dropout（如果有）
- 数据划分

固定 `torch.manual_seed(0)` + `Generator` 才能复现实验。W3 的 `make_classification(seed=...)` 和 `randperm(generator=...)` 都固定了。

### Q4. batch_size 改了，训练会怎样？

- 小 batch：梯度噪声大，可能正则化效果好，但训练慢/不稳定。
- 大 batch：梯度稳、吞吐高，但内存大，可能需要调大 lr。
- 2C2G 上先用 32；不要为了“快”盲目加大。

### Q5. `model.train()` 和 `model.eval()` 到底改了什么？

对这个小线性模型没有区别；对含有：

- Dropout：train 随机丢弃，eval 关闭。
- BatchNorm：train 用 batch 统计并更新 running stats，eval 用 running stats。

所以评估前必须 `eval()`，训练前 `train()`。

### Q6. 为什么 CPU 训练这么慢？

CPU 没有 GPU 的并行矩阵单元；但 W3 的模型只有 2 个输入/2 个输出，数据 512 条，慢不到哪去。真正慢的是：

- 大模型/大 batch
- 数据加载（I/O/预处理）
- Python 循环开销

W3 的目标是理解流程，不是性能。GPU 优化在 S1/S3。

### Q7. `state_dict` 里是什么？为什么要保存它？

`state_dict` 是模型所有参数/缓冲区的字典：

```python
torch.save(model.state_dict(), "tiny_model.pt")
```

它不保存模型类定义，只保存张量。加载时要先创建同样的模型结构：

```python
model = nn.Linear(2, 2)
model.load_state_dict(torch.load("tiny_model.pt"))
model.eval()
```

比 `torch.save(model)` 更可控、跨版本更稳。

### Q8. 为什么不用 GPU？

- 环境是 2C2G，无 GPU。
- W3 目标是 Tensor/autograd/DataLoader 基础，CPU 足够。
- GPU 代码（`.to(device)`、CUDA、显存）在 S1/S2 的 4090 阶段再学。

先把 CPU 闭环跑通，后面换设备只是 `tensor.to(device)` 的差别。
