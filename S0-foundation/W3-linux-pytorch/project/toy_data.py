"""
toy_data.py
===========

生成一个完全离线的二维二分类数据集，避免下载任何数据。

数据分布：
- 类别 0：中心 (-1, -1)
- 类别 1：中心 (1, 1)
- 每个样本加上高斯噪声

这样可以在 2C2G CPU 上快速跑 DataLoader / 训练循环。
"""

from __future__ import annotations

import torch
from torch import Tensor


def make_classification(
    n_samples: int = 256,
    noise: float = 0.7,
    seed: int = 0,
) -> tuple[Tensor, Tensor]:
    """返回 (features, labels)。

    features: [n_samples, 2]，float32
    labels:   [n_samples]，int64（CrossEntropyLoss 需要 long 标签）
    """

    # Generator 固定随机种子，保证每次生成的数据一致，实验可复现
    generator = torch.Generator().manual_seed(seed)

    # randint(0, 2, ...) 生成 0/1 标签；区间是 [0, 2)
    labels = torch.randint(0, 2, (n_samples,), generator=generator)

    # 两个类别的中心点
    centers = torch.tensor(
        [[-1.0, -1.0], [1.0, 1.0]],
        dtype=torch.float32,
    )

    # centers[labels] 用标签做索引，得到每个样本的中心
    # randn 生成标准正态噪声，乘以 noise 控制重叠程度
    features = centers[labels] + noise * torch.randn(
        n_samples, 2, generator=generator
    )

    return features, labels


if __name__ == "__main__":
    # 直接运行本文件时，打印形状和前 5 条数据
    features, labels = make_classification(8, seed=0)
    print("features shape:", tuple(features.shape))
    print("labels shape:  ", tuple(labels.shape))
    print("features:\n", features)
    print("labels:  ", labels)
