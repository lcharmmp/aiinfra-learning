"""
Day 3 示例：Tensor 基础。

运行方式（需要先安装 CPU PyTorch）：

    python3 examples/day3_tensor_basics.py
"""

import torch


def main() -> None:
    print("=== 创建 ===")
    a = torch.tensor([[1, 2], [3, 4]])
    print("a =\n", a)
    print("a.dtype =", a.dtype)         # int64
    print("a.shape =", tuple(a.shape))  # (2, 2)

    f = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
    print("f.dtype =", f.dtype)         # float32

    print("\n=== 常用创建函数 ===")
    print("zeros(2, 3):\n", torch.zeros(2, 3))
    print("ones(2, 3):\n", torch.ones(2, 3))
    print("arange(0, 5):", torch.arange(0, 5))
    print("randn(2, 2):\n", torch.randn(2, 2))

    print("\n=== 索引与 item ===")
    print("a[0] =", a[0])
    print("a[:, 1] =", a[:, 1])
    print("a[0, 1].item() =", a[0, 1].item())

    print("\n=== 广播 ===")
    col = torch.tensor([[1.0], [2.0]])       # [2, 1]
    row = torch.tensor([10.0, 20.0, 30.0])   # [3]
    print("col + row =\n", col + row)        # [2, 3]

    print("\n=== 矩阵乘法 ===")
    x = torch.randn(2, 3)
    y = torch.randn(3, 4)
    print("(x @ y).shape =", tuple((x @ y).shape))
    print("(x @ y).shape =", tuple(torch.matmul(x, y).shape))

    print("\n=== reshape / view ===")
    t = torch.arange(6)
    print("t.reshape(2, 3):\n", t.reshape(2, 3))
    print("t.view(3, 2):\n", t.view(3, 2))

    print("\n=== cat / stack ===")
    p = torch.tensor([1, 2])
    q = torch.tensor([3, 4])
    print("cat:", torch.cat([p, q]))
    print("stack:\n", torch.stack([p, q]))

    print("\n=== 设备 ===")
    print("默认 device:", a.device)
    print("CUDA 可用:", torch.cuda.is_available())
    print("W3 全程使用 CPU。")


if __name__ == "__main__":
    main()
