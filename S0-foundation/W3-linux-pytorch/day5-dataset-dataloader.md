# Day 5 · Dataset 与 DataLoader

> 阶段：S0 地基期 · W3 第 5 天
> 日期：2026-12-04（周五）
> 今日交付：能写自定义 Dataset；能解释 DataLoader 的 `batch_size/shuffle/num_workers`

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾 autograd | 口述 zero_grad |
| 0:15 - 1:00 | Dataset 协议 + 自定义 Dataset | 能写 `__len__/__getitem__` |
| 1:00 - 1:40 | TensorDataset | 跑通 |
| 1:40 - 2:30 | DataLoader 参数 + batch 形状 | 能解释每个参数 |
| 2:30 - 3:00 | 跑示例 + 记录 | 今日复盘 |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. Dataset 协议

PyTorch 的 Dataset 只需要两个方法：

```python
class ToyDataset:
    def __len__(self) -> int:
        # 返回样本数
        return len(self.features)

    def __getitem__(self, index: int):
        # 返回一条样本（可以是张量、元组、字典）
        return self.features[index], self.labels[index]
```

`DataLoader` 会：

1. 用 `len(dataset)` 知道总样本数。
2. 生成索引（是否打乱）。
3. 用 `dataset[i]` 取样本。
4. 用 `collate_fn` 把多条样本拼成 batch。

---

## 2. TensorDataset

```python
from torch.utils.data import TensorDataset

features = torch.randn(100, 2)
labels = torch.randint(0, 2, (100,))
dataset = TensorDataset(features, labels)

print(len(dataset))       # 100
print(dataset[0])         # (features[0], labels[0])
```

`TensorDataset` 按第 0 维对齐多个张量；适合“特征和标签都已经在内存里”的小数据。

---

## 3. DataLoader

```python
from torch.utils.data import DataLoader

loader = DataLoader(
    dataset,
    batch_size=16,     # 每批样本数
    shuffle=True,      # 每个 epoch 打乱顺序
    num_workers=0,     # 加载数据的子进程数
    drop_last=False,   # 是否丢掉最后一个不完整 batch
)
```

### 3.1 `batch_size`

- 越大：吞吐高、内存占用大、梯度更稳。
- 越小：内存小、噪声大、训练慢。
- 2C2G 上先用 8/16/32 试。

### 3.2 `shuffle`

- 训练集：`True`，避免模型记住样本顺序。
- 验证/测试：`False`，保证结果可复现。
- 打乱使用全局随机种子；`torch.manual_seed` 可复现。

### 3.3 `num_workers`

- `0`：主进程加载，最简单、内存最省。
- `>0`：子进程并行加载，CPU 密集预处理时更快；每个 worker 会复制数据/进程开销。
- 2C2G：用 `0`；否则内存容易翻倍/OOM。

### 3.4 `drop_last`

- `True`：丢掉最后一个不满 batch 的样本；适合 batch norm 等要求固定 batch 的场景。
- `False`：保留最后一批（可能小于 batch_size）；W3 用 False。

### 3.5 迭代

```python
for epoch in range(3):
    for batch_index, (features, labels) in enumerate(loader):
        print(features.shape, labels.shape)
```

`len(loader)` = `ceil(len(dataset)/batch_size)`（`drop_last=False`）。

---

## 4. 自定义 Dataset 示例

```python
class ToyDataset(Dataset):
    def __init__(self, n_samples=20, seed=0):
        generator = torch.Generator().manual_seed(seed)
        self.features = torch.randn(n_samples, 3, generator=generator)
        self.labels = (self.features[:, 0] > 0).long()

    def __len__(self):
        return len(self.features)

    def __getitem__(self, index):
        return self.features[index], self.labels[index]
```

要点：

- `__getitem__` 的返回值可以是任意结构；DataLoader 默认会拼成 batch。
- 标签用 `.long()`，因为 `CrossEntropyLoss` 需要 int64。
- 不要在 `__getitem__` 里做重 I/O；大数据用 `num_workers` 或预加载。

---

## 5. 跑示例

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# 运行 Dataset/DataLoader 示例
python3 examples/day5_dataset_dataloader.py
```

观察：

- `len(dataset)` 和 `len(loader)`
- 每个 batch 的 shape
- 最后一个 batch 是否小于 batch_size
- `shuffle=True/False` 的顺序差异

---

## 6. 提交

```bash
# git add：暂存示例/笔记
git add S0-foundation/W3-linux-pytorch

# git commit：提交
# -m：提交说明
git commit -m "feat: add W3 Dataset/DataLoader examples"
```

---

## 7. 明日预告

Day 6 综合：

- `toy_data.py` 合成数据
- train/val 划分
- DataLoader + `Linear(2,2)`
- 训练循环 + 评估 + 保存 `state_dict`

---

## 8. 复盘问答

> 这些问题来自 Dataset/DataLoader。先自己答，再看解析。

### Q1. `num_workers` 设多少合适？

- 2C2G：`0`。每个 worker 是独立进程，会复制数据/占内存。
- 本地多核/大数据：从 `2` 或 `4` 开始，观察 CPU/内存。
- 不要一上来设 8/16；worker 不是越多越快，受 CPU 核数、I/O、GIL 影响。

W3 的目标是跑通，不是压满 CPU。

### Q2. `shuffle=True` 为什么验证集不用？

验证集需要**可复现**的评估结果；打乱不影响指标，但会让每次顺序不同，调试困难。训练集打乱是为了打破样本顺序相关性。

### Q3. `drop_last=True` 什么时候用？

- 模型要求固定 batch 大小（如某些 BatchNorm/分布式训练）。
- 最后一批太小，统计不稳定。
- 数据量很大，丢几个样本无所谓。

W3 的 `drop_last=False`，保留所有样本。

### Q4. `collate_fn` 是什么？

DataLoader 默认把 `[dataset[i], ...]` 拼成 batch：

- 张量：`torch.stack`
- 元组/列表：递归拼接
- 字典：按 key 拼接

自定义 `collate_fn` 用于变长序列/padding/特殊结构：

```python
def collate_fn(batch):
    features, labels = zip(*batch)
    return torch.stack(features), torch.tensor(labels)
```

W3 不需要自定义。

### Q5. `IterableDataset` 和 `Dataset` 有什么区别？

- `Dataset`：索引式，支持 `dataset[i]`、随机访问、`shuffle`。
- `IterableDataset`：流式，实现 `__iter__`，适合日志/大数据/不能随机访问的数据源；`shuffle` 需要自己处理。

W3 用 `Dataset`；JSONL/超大文件可以考虑 `IterableDataset`。

### Q6. `pin_memory=True` 有什么用？

它把 batch 放到“锁页内存”，GPU 从 CPU 拷贝更快。

- CPU 训练：不需要，`pin_memory=False`。
- GPU 训练：可以开，配合 `non_blocking=True`。
- 2C2G 无 GPU：不要开。

### Q7. 一个 epoch 是什么？

把训练集完整遍历一次叫一个 epoch。

```python
for epoch in range(10):          # 10 个 epoch
    for batch in loader:         # 每个 epoch 遍历所有 batch
        ...
```

epoch 数不是越多越好；看验证集指标/过拟合。

### Q8. batch_size 和 learning rate 有什么关系？

一般 batch 越大，梯度噪声越小，可以用更大的 learning rate；但这不是线性关系。

W3 用 `batch_size=32, lr=0.1` 只是玩具设置；W4 会系统调。先用小数据观察 loss 是否下降，不要一上来调参。
