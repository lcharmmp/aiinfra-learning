"""
train_tiny.py
=============

在 CPU 上训练一个极小的二维二分类模型。

运行方式（在 project/ 目录下）：

    python3 train_tiny.py

这个脚本是 W3 的交付物：
- TensorDataset + DataLoader
- 训练/验证划分
- forward / loss / backward / optimizer.step
- train() / eval() / no_grad()
- 保存 state_dict

模型很小（Linear(2, 2)），2C2G 也能跑。
"""

from __future__ import annotations

import torch
from torch import nn
from torch.utils.data import DataLoader, Subset, TensorDataset

from toy_data import make_classification


def make_loaders(
    n_samples: int = 512,
    batch_size: int = 32,
    train_ratio: float = 0.8,
    seed: int = 0,
) -> tuple[DataLoader, DataLoader]:
    """生成数据并划分 train/val，返回两个 DataLoader。"""

    features, labels = make_classification(
        n_samples=n_samples,
        noise=0.7,
        seed=seed,
    )
    dataset = TensorDataset(features, labels)

    # 用固定 seed 打乱索引，保证每次划分一致
    generator = torch.Generator().manual_seed(seed)
    indices = torch.randperm(len(dataset), generator=generator).tolist()

    n_train = int(len(dataset) * train_ratio)
    train_dataset = Subset(dataset, indices[:n_train])
    val_dataset = Subset(dataset, indices[n_train:])

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=0,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0,
    )
    return train_loader, val_loader


def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    loss_fn: nn.Module,
    optimizer: torch.optim.Optimizer,
) -> float:
    """训练一个 epoch，返回平均 loss。"""

    # train() 会启用 dropout/batchnorm 的训练行为；这个小模型没有，
    # 但养成习惯：训练前显式调用。
    model.train()

    total_loss = 0.0
    total_samples = 0

    for features, labels in loader:
        # 1. 清空上一步的梯度（PyTorch 默认累加梯度）
        optimizer.zero_grad()

        # 2. forward
        logits = model(features)

        # 3. loss
        loss = loss_fn(logits, labels)

        # 4. backward：计算梯度
        loss.backward()

        # 5. 更新参数
        optimizer.step()

        # loss.item() 把 0 维张量转成 Python float
        total_loss += loss.item() * features.size(0)
        total_samples += features.size(0)

    return total_loss / total_samples


@torch.no_grad()
def evaluate(model: nn.Module, loader: DataLoader) -> float:
    """计算准确率；@torch.no_grad() 关闭梯度，省内存。"""

    # eval() 会关闭 dropout、固定 batchnorm 统计量
    model.eval()

    correct = 0
    total = 0

    for features, labels in loader:
        logits = model(features)
        # argmax(dim=1)：每个样本在 2 个类别里取分数更大的下标
        predictions = logits.argmax(dim=1)
        correct += (predictions == labels).sum().item()
        total += labels.size(0)

    return correct / total


def main() -> None:
    # 固定全局随机种子，保证初始化/打乱可复现
    torch.manual_seed(0)

    train_loader, val_loader = make_loaders()

    # 输入 2 维，输出 2 类
    model = nn.Linear(2, 2)

    # 多分类交叉熵；内部会做 softmax
    loss_fn = nn.CrossEntropyLoss()

    # 随机梯度下降；lr 是学习率
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

    for epoch in range(1, 21):
        loss = train_one_epoch(model, train_loader, loss_fn, optimizer)
        accuracy = evaluate(model, val_loader)
        print(f"epoch {epoch:02d} | loss={loss:.4f} | val_acc={accuracy:.3f}")

    # 只保存参数（state_dict），不保存整个模型对象
    torch.save(model.state_dict(), "tiny_model.pt")
    print("saved tiny_model.pt")


if __name__ == "__main__":
    main()
