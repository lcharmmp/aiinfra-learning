# PyTorch Tensor / autograd 一页纸

---

## 安装（CPU）

```bash
# -m venv：创建虚拟环境
python3 -m venv .venv

# source：激活
source .venv/bin/activate

# -m pip：用当前 Python 的 pip
# --index-url：CPU wheel 索引
python3 -m pip install --index-url https://download.pytorch.org/whl/cpu torch
```

验证：

```bash
# -c：执行一段代码
python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

---

## Tensor 创建

```python
import torch

torch.tensor([[1, 2], [3, 4]])      # 从列表
torch.zeros(2, 3)                   # 全 0
torch.ones(2, 3)                    # 全 1
torch.arange(0, 5)                  # [0,1,2,3,4]
torch.randn(2, 2)                   # 标准正态
torch.randint(0, 2, (4,))           # [0,2) 整数
torch.eye(3)                        # 单位矩阵
```

属性：

```python
t.shape / tuple(t.shape)
t.dtype
t.device
t.numel()
t.item()          # 仅单元素
```

dtype 字节：

```text
float32=4  float16=2  int64=8  bool=1
```

---

## 索引/形状

```python
a[0]              # 第一行
a[:, 1]           # 第二列
a[0, 1].item()    # 标量

t.reshape(2, 3)   # 必要时复制
t.view(3, 2)      # 要求连续，零拷贝
m.T               # 转置
m.permute(1, 0)   # 重排维度
torch.cat([p, q])     # 沿已有维度拼接
torch.stack([p, q])   # 新建一维
t.squeeze() / t.unsqueeze(0)
```

---

## 广播

从右往左对齐，每维满足：

```text
相等 or 一个是 1 or 一个缺失
```

```python
[2,1] + [3] -> [2,3]
[4,1,3] + [2,3] -> [4,2,3]
[2,3] + [2,4] -> 报错
```

---

## 矩阵乘法

```python
x @ y                    # 运算符
torch.matmul(x, y)       # 函数
```

`[a,b] @ [b,c] -> [a,c]`；内维必须相等。

---

## autograd

```python
x = torch.tensor(2.0, requires_grad=True)
y = x**2 + 3*x + 1
y.backward()
print(x.grad)   # 7.0
```

- `requires_grad=True`：追踪计算图。
- 叶子张量默认保留 `.grad`。
- 非标量输出 `backward` 需要传 gradient。

### 梯度累加

```python
optimizer.zero_grad()   # 每步清空
# 或 param.grad.zero_()
```

### `no_grad` / `detach`

```python
with torch.no_grad():
    y = x * 2          # 不建图

z = (x * 2).detach()   # 断开单个张量
```

### 更新参数

```python
with torch.no_grad():
    w -= lr * w.grad
```

或直接 `optimizer.step()`。

---

## 常见报错

| 报错 | 原因 | 修法 |
|---|---|---|
| `element 0 of tensors does not require grad` | 输入不需要梯度/图断了 | 检查 `requires_grad`、`detach`、`no_grad` |
| `grad can be implicitly created only for scalar outputs` | 非标量 backward | `y.backward(torch.ones_like(y))` |
| `Trying to backward through the graph a second time` | 图已释放 | 重新 forward 或 `retain_graph=True` |
| `a leaf Variable ... in-place operation` | 对叶子张量原地改 | 用 `no_grad` 或非原地运算 |
| `Expected all tensors to be on the same device` | 设备不一致 | `.to(device)` |
| `mat1 and mat2 shapes cannot be multiplied` | 内维不匹配 | 检查/调整 shape |
