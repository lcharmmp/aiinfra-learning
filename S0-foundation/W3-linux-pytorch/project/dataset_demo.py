"""
dataset_demo.py
===============

演示 TensorDataset + DataLoader 的最小用法。

运行方式（在 project/ 目录下）：

    python3 dataset_demo.py
"""

from __future__ import annotations

import torch
from torch.utils.data import DataLoader, TensorDataset

from toy_data import make_classification


def main() -> None:
    # 生成 100 条二维数据
    features, labels = make_classification(n_samples=100, noise=0.2, seed=1)

    # TensorDataset 把多个张量按第 0 维对齐，组成 (features[i], labels[i])
    dataset = TensorDataset(features, labels)

    # DataLoader 负责切 batch、打乱、并行加载
    # batch_size=16：每批 16 条
    # shuffle=True：每个 epoch 重新打乱顺序（训练集常用）
    # num_workers=0：在主进程加载，2C2G 上最稳
    loader = DataLoader(
        dataset,
        batch_size=16,
        shuffle=True,
        num_workers=0,
    )

    print("dataset size:", len(dataset))
    print("batch count: ", len(loader))

    for epoch in range(2):
        # 每个 epoch 会重新遍历 loader；shuffle=True 时顺序不同
        for batch_index, (batch_features, batch_labels) in enumerate(loader):
            if batch_index == 0:
                print(
                    f"epoch {epoch} first batch: "
                    f"features={tuple(batch_features.shape)}, "
                    f"labels={tuple(batch_labels.shape)}"
                )

        # 打印最后一个 batch 的大小，观察是否能被 batch_size 整除
        last_features, last_labels = batch_features, batch_labels
        print(
            f"epoch {epoch} last batch: "
            f"features={tuple(last_features.shape)}, "
            f"labels={tuple(last_labels.shape)}"
        )


if __name__ == "__main__":
    main()
