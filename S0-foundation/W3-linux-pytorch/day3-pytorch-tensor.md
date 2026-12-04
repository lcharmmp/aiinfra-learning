# Day 3 · PyTorch 安装 + Tensor 基础

> 阶段：S0 地基期 · W3 第 3 天
> 日期：2026-12-02（周三）
> 今日交付：CPU 版 PyTorch 可用；能解释 Tensor 的 shape/dtype/device/broadcast/matmul

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:20 | 回顾 Linux | 口述 inode/权限 |
| 0:20 - 1:00 | venv + 安装 CPU PyTorch | `import torch` 成功 |
| 1:00 - 2:10 | Tensor 创建/属性/索引/广播/matmul | 跑通示例 |
| 2:10 - 2:40 | reshape/view/cat/stack | 能解释区别 |
| 2:40 - 3:00 | 记录显存/内存账 | 笔记 |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. 安装 CPU 版 PyTorch

### 1.1 先建虚拟环境

```bash
# cd：进入 W3 项目
cd /root/aiinfra/S0-foundation/W3-linux-pytorch/project

# python3 -m：把模块当脚本运行（-m = module）
# venv：Python 标准库的虚拟环境模块
# .venv：虚拟环境目录名
python3 -m venv .venv

# source：在当前 shell 执行激活脚本
source .venv/bin/activate

# 确认当前 python 是虚拟环境里的
# which：在 PATH 里查找可执行文件
which python
```

激活后命令行前面会出现 `(.venv)`。

### 1.2 安装 CPU wheel

```bash
# python3 -m pip：用当前 Python 的 pip 模块
# install：安装
# --index-url：指定包索引
#   https://download.pytorch.org/whl/cpu 是 PyTorch 官方 CPU wheel 索引
# torch：包名
python3 -m pip install --index-url https://download.pytorch.org/whl/cpu torch
```

为什么不直接 `pip install torch`：

- 默认 PyPI 的 Linux torch 可能带 CUDA 依赖，几个 GB。
- 你没有 GPU（2C2G），CUDA 包纯浪费磁盘/内存。
- CPU wheel 小得多，够 W3 用。

如果网络慢/不通，可以换镜像或稍后重试；不要装 CUDA 版。

### 1.3 验证

```bash
# -c：直接执行一段 Python 代码
# torch.__version__：版本
# torch.cuda.is_available()：是否有 CUDA；W3 应为 False
python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

2C2G 上 `import torch` 会占几百 MB 内存；一次只跑一个 Python 进程。

如果输出里有 `Failed to initialize NumPy` 警告：

- W3 的代码不用 NumPy，可以忽略。
- 想消除：

  ```bash
  # python3 -m pip：用当前 Python 的 pip 模块
  # install numpy：安装 NumPy（小包）
  python3 -m pip install numpy
  ```

---

## 2. Tensor 创建

```python
import torch

# 从列表创建；dtype 自动推断（int -> int64）
a = torch.tensor([[1, 2], [3, 4]])

# 指定 dtype
f = torch.tensor([[1.0, 2.0], [3.0, 4.0]], dtype=torch.float32)

# 常用创建函数
torch.zeros(2, 3)          # 全 0
torch.ones(2, 3)           # 全 1
torch.arange(0, 5)         # [0,1,2,3,4]
torch.randn(2, 2)          # 标准正态
torch.randint(0, 2, (4,))  # [0,2) 的随机整数
torch.eye(3)               # 单位矩阵
```

### 2.1 shape / dtype / device

```python
print(a.shape)     # torch.Size([2, 2])
print(tuple(a.shape))  # (2, 2)
print(a.dtype)     # torch.int64
print(a.device)    # cpu
print(a.numel())   # 元素个数
```

W3 全程 `device=cpu`；后面 GPU 阶段才需要 `.to("cuda")`。

### 2.2 索引

```python
print(a[0])        # 第一行
print(a[:, 1])     # 第二列
print(a[0, 1])     # 标量张量
print(a[0, 1].item())  # Python int
```

`.item()` 只能用于单元素张量；多元素会报错。

---

## 3. 广播与矩阵乘法

### 3.1 广播规则

从右往左对齐维度，每一维满足：

- 相等，或
- 其中一个是 1，或
- 其中一个不存在（补 1）

```python
col = torch.tensor([[1.0], [2.0]])      # [2, 1]
row = torch.tensor([10.0, 20.0, 30.0])  # [3]
print(col + row)                        # [2, 3]
```

### 3.2 矩阵乘法

```python
x = torch.randn(2, 3)
y = torch.randn(3, 4)
z = x @ y            # [2, 4]
z = torch.matmul(x, y)
```

规则：`[2,3] @ [3,4] -> [2,4]`，内维必须相等。

### 3.3 reshape / view

```python
t = torch.arange(6)
t.reshape(2, 3)   # 形状变成 [2,3]
t.view(3, 2)      # 也变成 [3,2]
```

区别：

- `view` 要求内存连续，不复制；不满足时可能报错。
- `reshape` 在必要时会复制，更宽容。
- 不确定时用 `reshape`；确认连续且想要零拷贝时用 `view`。

### 3.4 transpose / permute

```python
m = torch.randn(2, 3)
m.T                     # [3,2]
m.permute(1, 0)         # [3,2]
m.permute(0, 1)         # 原形状
```

### 3.5 cat / stack

```python
p = torch.tensor([1, 2])
q = torch.tensor([3, 4])

torch.cat([p, q])       # [4]，沿已有维度拼接
torch.stack([p, q])     # [2,2]，新建一维
```

---

## 4. 跑示例

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# 运行 Tensor 示例
python3 examples/day3_tensor_basics.py
```

示例覆盖：创建、dtype、shape、索引、广播、matmul、reshape/view、cat/stack、device。

---

## 5. 记录内存账

在 `notes/2026-12-02.md` 里记：

```text
torch 版本：
是否 CUDA：
一个 [1024, 1024] float32 张量占多少 MB：
一个 [32, 512, 4096] float32 张量占多少 MB：
当前 free -h 的 available：
```

计算：元素数 × 每元素字节数 / 1024 / 1024。

---

## 6. Git 提交

如果 W3 是新目录：

```bash
# git add：把 W3 目录加入暂存区
# .：当前目录及子目录（遵守 .gitignore）
git add S0-foundation/W3-linux-pytorch

# git commit：提交
# -m：提交说明
git commit -m "feat: add W3 PyTorch CPU basics"
```

注意不要提交 `.venv/`、`*.pt`、`__pycache__/`。

---

## 7. 明日预告

Day 4 autograd：

- `requires_grad`
- 计算图
- `backward` / `.grad`
- `zero_grad` / `no_grad` / `detach`
- 手写线性回归

---

## 8. 复盘问答

> 这些问题来自 Tensor 基础。先自己答，再看解析。

### Q1. Tensor 和 NumPy ndarray 有什么区别？

- Tensor 可以在 CPU/GPU 上运行，支持自动求导，支持分布式/半精度等。
- ndarray 只支持 CPU，不支持 autograd。
- 两者可以互转：`torch.from_numpy(arr)`、`tensor.numpy()`（CPU、共享内存时注意）。

W3 用 Tensor 是因为后面要 autograd；纯数值计算 NumPy 也很够。

### Q2. `torch.tensor` 和 `torch.Tensor` 有什么区别？

- `torch.tensor(data)`：推荐，按数据推断 dtype，复制数据。
- `torch.Tensor(data)`：旧式构造，默认 float32，行为更隐晦。
- 创建空张量用 `torch.empty`，全 0 用 `torch.zeros`。

统一用 `torch.tensor`/`zeros`/`ones`/`randn`，不要用 `torch.Tensor` 构造。

### Q3. `view` 和 `reshape` 怎么选？

- `view`：要求连续内存，零拷贝；不满足时报错。
- `reshape`：必要时复制，兼容性更好。

不确定时用 `reshape`；性能敏感且确认连续时用 `view`。转置后通常不连续，`view` 可能失败。

### Q4. 广播规则怎么记？

从右往左对齐，每一维满足：

```text
相等 or 其中一个是 1 or 其中一个缺失
```

例子：

```text
[2,1] + [3] -> [2,3]
[4,1,3] + [2,3] -> [4,2,3]
[2,3] + [2,4] -> 报错（3 != 4）
```

### Q5. 矩阵乘法维度不匹配怎么排查？

`[a,b] @ [c,d]` 要求 `b == c`，输出 `[a,d]`。

看报错里的两个 shape，先确认内维；必要时用 `transpose/permute/reshape` 调整。不要盲目 `squeeze`。

### Q6. 为什么 `.item()` 会报错？

`.item()` 只能用于**单元素**张量：

```python
torch.tensor(3.0).item()      # 3.0
torch.tensor([1.0]).item()    # 1.0
torch.tensor([1.0, 2.0]).item()  # RuntimeError
```

多元素先 `sum()`/`mean()`/取索引，再 `.item()`。

### Q7. CPU 上需要 `.to(device)` 吗？

W3 不需要，所有张量默认 CPU。写通用代码时可以：

```python
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
tensor = tensor.to(device)
```

但在 2C2G 上 `cuda.is_available()` 是 False，始终 CPU。

### Q8. 一个张量占多少内存？

`元素数 × 每元素字节数`。

- `float32`：4 字节
- `float16`：2 字节
- `int64`：8 字节
- `bool`：1 字节

例：`[1024, 1024] float32` = 1,048,576 × 4 ≈ 4 MB。

训练时还要算梯度、优化器状态、激活，实际占用远大于权重本身；W4 会细算。
