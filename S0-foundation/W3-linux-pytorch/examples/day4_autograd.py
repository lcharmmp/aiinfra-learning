"""
Day 4 示例：autograd。

运行方式（需要先安装 CPU PyTorch）：

    python3 examples/day4_autograd.py
"""

import torch


def scalar_demo() -> None:
    print("=== 1. 标量梯度 ===")
    x = torch.tensor(2.0, requires_grad=True)
    y = x**2 + 3 * x + 1
    y.backward()
    print("y =", y.item())
    print("dy/dx =", x.grad.item())  # 2x + 3 = 7


def linear_regression_demo() -> None:
    print("\n=== 2. 手写线性回归 ===")
    x = torch.linspace(-1, 1, 100)
    y = 3.0 * x + 2.0

    w = torch.tensor(0.0, requires_grad=True)
    b = torch.tensor(0.0, requires_grad=True)
    lr = 0.1

    for step in range(1, 101):
        predictions = w * x + b
        loss = ((predictions - y) ** 2).mean()

        # 清空上一步梯度
        if w.grad is not None:
            w.grad.zero_()
        if b.grad is not None:
            b.grad.zero_()

        loss.backward()

        # 更新参数不要记录进计算图
        with torch.no_grad():
            w -= lr * w.grad
            b -= lr * b.grad

        if step in (1, 10, 50, 100):
            print(
                f"step {step:3d} | loss={loss.item():.6f} "
                f"| w={w.item():.3f} | b={b.item():.3f}"
            )


def detach_demo() -> None:
    print("\n=== 3. detach / no_grad ===")
    x = torch.tensor(2.0, requires_grad=True)
    y = x * 2
    z = y.detach()

    print("y.requires_grad =", y.requires_grad)
    print("z.requires_grad =", z.requires_grad)

    with torch.no_grad():
        w = x * 3
    print("no_grad 下的 w.requires_grad =", w.requires_grad)


if __name__ == "__main__":
    scalar_demo()
    linear_regression_demo()
    detach_demo()
