"""
Day 5 示例：Dataset + DataLoader。

运行方式（需要先安装 CPU PyTorch）：

    python3 examples/day5_dataset_dataloader.py
"""

from __future__ import annotations

import torch
from torch.utils.data import DataLoader, Dataset, TensorDataset


class ToyDataset(Dataset):
    """自定义 Dataset：必须实现 __len__ 和 __getitem__。"""

    def __init__(self, n_samples: int = 20, seed: int = 0) -> None:
        generator = torch.Generator().manual_seed(seed)
        self.features = torch.randn(n_samples, 3, generator=generator)
        # 用第一个特征的正负作为标签，制造一个可学习的简单规律
        self.labels = (self.features[:, 0] > 0).long()

    def __len__(self) -> int:
        # DataLoader 需要知道数据集大小
        return len(self.features)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        # 返回一条样本；DataLoader 会把多条拼成 batch
        return self.features[index], self.labels[index]


def main() -> None:
    print("=== 1. 自定义 Dataset ===")
    dataset = ToyDataset(n_samples=10, seed=0)
    print("len(dataset) =", len(dataset))
    feature, label = dataset[0]
    print("dataset[0]: feature.shape =", tuple(feature.shape), "label =", label.item())

    print("\n=== 2. TensorDataset ===")
    features = torch.randn(10, 2)
    labels = torch.randint(0, 2, (10,))
    tensor_dataset = TensorDataset(features, labels)
    print("len(tensor_dataset) =", len(tensor_dataset))
    print("tensor_dataset[0] shapes:", tuple(tensor_dataset[0][0].shape), tensor_dataset[0][1].shape)

    print("\n=== 3. DataLoader ===")
    # batch_size=4：每批 4 条
    # shuffle=True：每个 epoch 打乱
    # num_workers=0：主进程加载（2C2G 最稳）
    loader = DataLoader(
        dataset,
        batch_size=4,
        shuffle=True,
        num_workers=0,
    )
    print("len(loader) =", len(loader))

    for batch_index, (batch_features, batch_labels) in enumerate(loader):
        print(
            f"batch {batch_index}: "
            f"features={tuple(batch_features.shape)}, "
            f"labels={tuple(batch_labels.shape)}"
        )

    print("\n=== 4. 关闭 shuffle 对比 ===")
    loader_no_shuffle = DataLoader(dataset, batch_size=4, shuffle=False)
    labels_order = [labels.tolist() for _, labels in loader_no_shuffle]
    print("不打乱的标签顺序:", labels_order)


if __name__ == "__main__":
    main()
