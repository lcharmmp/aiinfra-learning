"""
autograd_demo.py
================

演示 PyTorch 自动求导。

运行方式（在 project/ 目录下）：

    python3 autograd_demo.py
"""

from __future__ import annotations

import torch


def scalar_gradient_demo() -> None:
    """标量函数 y = x^2 + 3x + 1 在 x=2 处的梯度。"""

    # requires_grad=True：告诉 autograd 追踪这个张量的操作
    x = torch.tensor(2.0, requires_grad=True)

    # y 的计算图：x -> x^2 / 3x / +1 -> y
    y = x**2 + 3 * x + 1

    # backward()：从 y 反向传播，计算 dy/dx
    y.backward()

    # dy/dx = 2x + 3 = 7
    print("y =", y.item())
    print("dy/dx =", x.grad.item())


def linear_regression_demo() -> None:
    """手写梯度下降拟合 y = 3x + 2。"""

    # 构造一批一维数据
    x = torch.linspace(-1, 1, 100)
    true_w, true_b = 3.0, 2.0
    y = true_w * x + true_b

    # 参数初始化为 0；requires_grad=True 才会被 autograd 追踪
    w = torch.tensor(0.0, requires_grad=True)
    b = torch.tensor(0.0, requires_grad=True)

    lr = 0.1
    for step in range(1, 101):
        predictions = w * x + b
        loss = ((predictions - y) ** 2).mean()

        # 清空上一步梯度（否则会累加）
        if w.grad is not None:
            w.grad.zero_()
        if b.grad is not None:
            b.grad.zero_()

        loss.backward()

        # 更新参数时不能记录到计算图里，用 no_grad 包住
        with torch.no_grad():
            w -= lr * w.grad
            b -= lr * b.grad

        if step in (1, 10, 50, 100):
            print(f"step {step:3d} | loss={loss.item():.6f} | w={w.item():.3f} | b={b.item():.3f}")


def detach_demo() -> None:
    """detach() 返回一个不参与计算图的张量。"""

    x = torch.tensor(2.0, requires_grad=True)
    y = x * 2
    z = y.detach()   # z 与计算图断开，requires_grad=False

    print("y.requires_grad =", y.requires_grad)
    print("z.requires_grad =", z.requires_grad)


if __name__ == "__main__":
    print("1. 标量梯度")
    scalar_gradient_demo()
    print()

    print("2. 线性回归手写梯度下降")
    linear_regression_demo()
    print()

    print("3. detach")
    detach_demo()
