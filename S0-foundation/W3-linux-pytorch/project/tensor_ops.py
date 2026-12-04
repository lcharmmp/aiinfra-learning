"""
tensor_ops.py
=============

PyTorch Tensor 基础操作。

运行方式（在 project/ 目录下）：

    python3 tensor_ops.py
"""

from __future__ import annotations

import torch


def main() -> None:
    print("=== 1. 创建 ===")
    # 从 Python 列表创建；dtype 自动推断为 int64
    a = torch.tensor([[1, 2], [3, 4]])
    print("a =\n", a)

    # 指定 dtype
    f = torch.tensor([[1.0, 2.0], [3.0, 4.0]], dtype=torch.float32)
    print("f.dtype =", f.dtype)

    # 常用创建函数
    print("zeros:\n", torch.zeros(2, 3))
    print("ones:\n", torch.ones(2, 3))
    print("arange:", torch.arange(0, 5))
    print("randn:\n", torch.randn(2, 2))

    print("\n=== 2. 形状/类型/设备 ===")
    print("a.shape =", tuple(a.shape))
    print("a.dtype =", a.dtype)
    print("a.device =", a.device)
    print("a.numel() =", a.numel())

    print("\n=== 3. 索引/切片 ===")
    print("a[0] =", a[0])
    print("a[:, 1] =", a[:, 1])
    print("a[0, 1] =", a[0, 1].item())  # .item() 转 Python 标量

    print("\n=== 4. 广播 ===")
    x = torch.tensor([[1.0], [2.0]])          # shape [2, 1]
    y = torch.tensor([10.0, 20.0, 30.0])      # shape [3]
    print("x + y =\n", x + y)                 # 广播成 [2, 3]

    print("\n=== 5. 矩阵乘法 ===")
    m1 = torch.randn(2, 3)
    m2 = torch.randn(3, 4)
    print("(m1 @ m2).shape =", tuple((m1 @ m2).shape))
    print("torch.matmul(m1, m2).shape =", tuple(torch.matmul(m1, m2).shape))

    print("\n=== 6. reshape / view ===")
    t = torch.arange(6)
    print("reshape(2, 3):\n", t.reshape(2, 3))
    print("view(3, 2):\n", t.view(3, 2))
    # view 要求内存连续；reshape 会在必要时复制
    print("t.is_contiguous() =", t.is_contiguous())

    print("\n=== 7. transpose / permute ===")
    matrix = torch.randn(2, 3)
    print("matrix.T.shape =", tuple(matrix.T.shape))
    print("matrix.permute(1, 0).shape =", tuple(matrix.permute(1, 0).shape))

    print("\n=== 8. cat / stack ===")
    x1 = torch.tensor([1, 2])
    x2 = torch.tensor([3, 4])
    print("cat:", torch.cat([x1, x2]))       # 拼成一维
    print("stack:\n", torch.stack([x1, x2]))  # 堆成二维

    print("\n=== 9. squeeze / unsqueeze ===")
    z = torch.randn(1, 3, 1)
    print("z.shape =", tuple(z.shape))
    print("squeeze().shape =", tuple(z.squeeze().shape))
    print("unsqueeze(0).shape =", tuple(z.unsqueeze(0).shape))


if __name__ == "__main__":
    main()
