# Day 4 · autograd 与计算图

> 阶段：S0 地基期 · W3 第 4 天
> 日期：2026-12-03（周四）
> 今日交付：能解释 `requires_grad/backward/.grad/zero_grad/no_grad/detach`；手写线性回归梯度下降

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾 Tensor | 口述 broadcast |
| 0:15 - 1:00 | `requires_grad` / 计算图 / `backward` | 手算并验证梯度 |
| 1:00 - 1:40 | 梯度累加 / `zero_grad` | 能解释为什么清梯度 |
| 1:40 - 2:10 | `no_grad` / `detach` | 能区分两者 |
| 2:10 - 2:50 | 手写线性回归 | loss 下降 |
| 2:50 - 3:00 | 跑示例/提交 | 全绿 |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. `requires_grad` 与叶子张量

```python
import torch

x = torch.tensor(2.0, requires_grad=True)
y = x**2 + 3 * x + 1
y.backward()

print(x.grad)   # tensor(7.)
```

- `requires_grad=True`：autograd 追踪这个张量参与的所有操作。
- **叶子张量（leaf）**：用户直接创建的张量（如 `x`），默认保留 `.grad`。
- 非叶子张量（如 `y`）默认不保留 `.grad`，除非 `y.retain_grad()`。

```python
print(x.is_leaf)   # True
print(y.is_leaf)   # False
```

---

## 2. 计算图与 `backward`

```python
x = torch.tensor(2.0, requires_grad=True)
y = x**2 + 3 * x + 1
y.backward()
```

前向时，autograd 记录：

```text
x --square--> x^2
x --mul 3--> 3x
x^2 + 3x + 1 -> y
```

反向时，从 `y` 开始按链式法则求导：

```text
dy/dx = 2x + 3 = 7
```

`backward()` 默认只能对标量（0 维张量）调用；非标量需要传 `gradient` 参数：

```python
x = torch.tensor([1.0, 2.0], requires_grad=True)
y = x * 2          # [2]
# y.backward()     # 报错：grad can be implicitly created only for scalar outputs
y.backward(torch.tensor([1.0, 1.0]))  # 指定每个输出的“上游梯度”
print(x.grad)      # tensor([2., 2.])
```

---

## 3. 梯度累加与 `zero_grad`

PyTorch 默认把新梯度**加到** `.grad`，不是覆盖：

```python
x = torch.tensor(2.0, requires_grad=True)

y1 = x**2
y1.backward()
print(x.grad)   # 4

y2 = x**3
y2.backward()
print(x.grad)   # 4 + 12 = 16（累加了）
```

所以训练循环每步要清空：

```python
optimizer.zero_grad()
# 或者手动：
# for param in model.parameters():
#     if param.grad is not None:
#         param.grad.zero_()
```

为什么默认累加：

- 方便梯度累积（小显存模拟大 batch）。
- 方便多 loss 相加后一次 backward。
- 但普通训练必须记得清空。

---

## 4. `no_grad` 与 `detach`

```python
x = torch.tensor(2.0, requires_grad=True)
y = x * 2

# no_grad：这个 with 块里不构建计算图
with torch.no_grad():
    z = x * 3
print(z.requires_grad)   # False

# detach：返回一个与计算图断开的张量
w = y.detach()
print(w.requires_grad)   # False
```

区别：

| 用法 | 作用域 | 典型场景 |
|---|---|---|
| `torch.no_grad()` | with 块内所有操作 | 评估/推理、更新参数 |
| `tensor.detach()` | 单个张量 | 保存中间结果、停止梯度 |

评估时用 `@torch.no_grad()` 装饰器：

```python
@torch.no_grad()
def evaluate(model, loader):
    ...
```

---

## 5. 手写线性回归

```python
x = torch.linspace(-1, 1, 100)
y = 3.0 * x + 2.0

w = torch.tensor(0.0, requires_grad=True)
b = torch.tensor(0.0, requires_grad=True)
lr = 0.1

for step in range(100):
    predictions = w * x + b
    loss = ((predictions - y) ** 2).mean()

    # 清梯度
    if w.grad is not None:
        w.grad.zero_()
    if b.grad is not None:
        b.grad.zero_()

    loss.backward()

    # 更新参数时不要记录进计算图
    with torch.no_grad():
        w -= lr * w.grad
        b -= lr * b.grad
```

要点：

- `w`/`b` 是叶子张量，`requires_grad=True`。
- `loss.backward()` 计算 `dL/dw`、`dL/db`。
- 更新参数用 `no_grad`，否则会变成“对更新操作求导”，计算图越来越大。
- 也可以直接用 `optimizer.step()`，它内部就是 `no_grad` 更新。

---

## 6. 跑示例

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# 运行 autograd 示例
python3 examples/day4_autograd.py
```

示例覆盖：标量梯度、手写线性回归、`detach`/`no_grad`。

---

## 7. 提交

```bash
# git add：暂存改动
git add S0-foundation/W3-linux-pytorch

# git commit：提交
# -m：提交说明
git commit -m "feat: add W3 autograd examples"
```

---

## 8. 明日预告

Day 5 Dataset/DataLoader：

- `Dataset` 的 `__len__/__getitem__`
- `TensorDataset`
- `DataLoader` 的 `batch_size/shuffle/num_workers`
- 自定义 Dataset

---

## 9. 复盘问答

> 这些问题来自 autograd。先自己答，再看解析。

### Q1. 为什么每步训练要 `zero_grad()`？

因为 PyTorch 默认**累加**梯度：

```python
x.grad = 旧梯度 + 新梯度
```

不清空的话，第二步的梯度会包含第一步的，参数更新方向错误，loss 可能发散。

`optimizer.zero_grad()` 会把该优化器管理的所有参数梯度清零。

### Q2. 为什么 `x.grad` 是 `None`？

常见原因：

- `x.requires_grad` 不是 True。
- 没有调用 `backward()`。
- `x` 不是叶子张量，且没有 `retain_grad()`。
- 计算图中断（用了 `detach()`/`no_grad()`）。

检查：

```python
print(x.requires_grad, x.is_leaf)
```

### Q3. 非标量输出为什么不能直接 `backward()`？

反向传播需要“输出对参数的梯度”，标量输出天然是 1；非标量需要你指定每个输出分量的上游梯度：

```python
y = x * 2
y.backward(torch.ones_like(y))
```

训练 loss 通常是标量（`.mean()`/`.sum()`），所以可以直接 `backward()`。

### Q4. `retain_graph=True` 什么时候用？

默认 `backward()` 后计算图被释放，再次 `backward()` 会报错。需要多次反向时：

```python
loss.backward(retain_graph=True)
```

典型场景：同一个 forward 结果算多个 loss，或做梯度惩罚。普通训练不需要，滥用会占内存。

### Q5. 为什么更新参数要包在 `no_grad()` 里？

如果直接：

```python
w -= lr * w.grad
```

这是在构建计算图，`w` 会变成非叶子张量，历史图越来越大，甚至报 “leaf variable was used in an in-place operation”。

正确：

```python
with torch.no_grad():
    w -= lr * w.grad
```

`optimizer.step()` 内部已经这么做，所以用优化器时不用手动包。

### Q6. `detach()` 和 `no_grad()` 有什么区别？

- `detach()`：返回一个张量，和原计算图断开；原图还在。
- `no_grad()`：一个上下文，块内所有操作都不建图。

```python
with torch.no_grad():
    y = x * 2      # y 不需要梯度

z = (x * 2).detach()  # z 不需要梯度，但 x*2 的计算发生过
```

### Q7. 原地操作（in-place）为什么会报错？

autograd 需要保存前向的值来计算梯度；原地修改会破坏这些值。典型错误：

```text
a leaf Variable that requires grad is being used in an in-place operation
```

解决：

- 不要对需要梯度的叶子张量做 in-place（`+=`、`zero_()` 等），除非在 `no_grad` 里。
- 用 `x = x + 1` 代替 `x += 1`。
- 清零梯度用 `optimizer.zero_grad()` 或 `with torch.no_grad(): p.grad.zero_()`。

### Q8. 怎么检查梯度对不对？

- 手算简单函数（如 `x^2` 在 x=2 的梯度是 4）对照。
- 用 `torch.autograd.gradcheck` 做数值梯度检查（float64 输入）。
- 训练时观察 loss 是否下降；梯度爆炸/消失时打印 `grad.norm()`。
