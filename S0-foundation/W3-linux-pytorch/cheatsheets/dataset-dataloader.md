# Dataset / DataLoader 一页纸

---

## Dataset

```python
from torch.utils.data import Dataset

class ToyDataset(Dataset):
    def __init__(self, n=100, seed=0):
        g = torch.Generator().manual_seed(seed)
        self.x = torch.randn(n, 3, generator=g)
        self.y = (self.x[:, 0] > 0).long()

    def __len__(self):
        return len(self.x)

    def __getitem__(self, index):
        return self.x[index], self.y[index]
```

- `__len__`：样本数。
- `__getitem__`：返回一条样本。
- 标签给 `CrossEntropyLoss` 时用 `.long()`（int64）。

---

## TensorDataset

```python
from torch.utils.data import TensorDataset

dataset = TensorDataset(features, labels)
```

按第 0 维对齐多个张量；适合数据已经在内存里。

---

## DataLoader

```python
from torch.utils.data import DataLoader

loader = DataLoader(
    dataset,
    batch_size=16,     # 每批样本数
    shuffle=True,      # 每个 epoch 打乱
    num_workers=0,     # 子进程数；2C2G 用 0
    drop_last=False,   # 是否丢掉最后不完整 batch
    pin_memory=False,  # CPU 训练不需要
)
```

| 参数 | 含义 | 建议 |
|---|---|---|
| `batch_size` | 每批样本数 | 2C2G 先 8/16/32 |
| `shuffle` | 打乱顺序 | 训练 True，验证 False |
| `num_workers` | 加载子进程数 | 2C2G 用 0 |
| `drop_last` | 丢最后不完整 batch | 一般 False |
| `pin_memory` | 锁页内存，GPU 加速 | CPU 训练 False |
| `collate_fn` | 自定义 batch 拼接 | 变长序列时用 |

`len(loader)` = `ceil(len(dataset)/batch_size)`（drop_last=False）。

---

## 训练/验证划分

```python
from torch.utils.data import Subset

generator = torch.Generator().manual_seed(0)
indices = torch.randperm(len(dataset), generator=generator).tolist()
n_train = int(len(dataset) * 0.8)

train_dataset = Subset(dataset, indices[:n_train])
val_dataset = Subset(dataset, indices[n_train:])
```

---

## 训练循环

```python
model.train()
for features, labels in train_loader:
    optimizer.zero_grad()          # 清梯度
    logits = model(features)       # forward
    loss = loss_fn(logits, labels) # loss
    loss.backward()                # backward
    optimizer.step()               # 更新
```

评估：

```python
@torch.no_grad()
def evaluate(model, loader):
    model.eval()
    correct = 0
    total = 0
    for features, labels in loader:
        logits = model(features)
        preds = logits.argmax(dim=1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)
    return correct / total
```

要点：

- 训练前 `model.train()`，评估前 `model.eval()`。
- 评估用 `no_grad`。
- `loss.item()` 转 Python 标量。
- 固定 seed 可复现。

---

## 常见问题

| 现象 | 原因 | 修法 |
|---|---|---|
| `num_workers>0` 卡住/OOM | 2C2G 内存不足 | 设 0 |
| 最后一批 shape 不同 | 不整除 | `drop_last=True` 或接受 |
| 标签 dtype 错 | CrossEntropy 要 int64 | `.long()` |
| 训练 loss 不降 | 忘 `zero_grad`/lr/数据 | 按 Day 6 清单排查 |
| 验证指标波动大 | 验证集小/没 eval | 增大验证集/`eval()` |
