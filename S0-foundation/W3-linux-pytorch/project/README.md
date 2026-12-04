# W3 PyTorch CPU 基础项目

> 目标：在 2C2G CPU 上跑通 Tensor、autograd、Dataset/DataLoader 和一个极小的训练循环。
> 不下载数据、不需要 GPU；模型是 `Linear(2, 2)`，内存占用很小。

---

## 1. 文件

| 文件 | 用途 |
|---|---|
| `toy_data.py` | 生成离线二维二分类数据 |
| `tensor_ops.py` | Tensor 创建/形状/广播/矩阵乘法/reshape |
| `autograd_demo.py` | 标量梯度、手写线性回归、detach |
| `dataset_demo.py` | TensorDataset + DataLoader 切 batch |
| `train_tiny.py` | 训练/验证划分 + 训练循环 + 保存 state_dict |
| `tests/test_pipeline.py` | 数据形状、batch、autograd、一步训练测试 |

---

## 2. 安装 CPU PyTorch

```bash
# cd：进入项目目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch/project

# python3 -m：把模块当脚本运行（-m = module）
# venv：标准库虚拟环境模块
# .venv：虚拟环境目录
python3 -m venv .venv

# source：在当前 shell 执行激活脚本
source .venv/bin/activate

# python3 -m pip：用当前 Python 的 pip 模块
# install：安装
# --index-url：指定包索引；这里用 PyTorch 官方 CPU wheel 索引
# torch：包名（不写版本则装最新）
python3 -m pip install --index-url https://download.pytorch.org/whl/cpu torch
```

验证：

```bash
# -c：直接执行一段 Python 代码
python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

预期：

```text
2.x.x False
```

`False` 表示没有 CUDA；W3 本来就用 CPU，正常。

如果 `import torch` 出现 `Failed to initialize NumPy` 警告：

- W3 的代码不使用 NumPy，可以忽略。
- 想消除警告：

  ```bash
  # python3 -m pip：用当前 Python 的 pip 模块
  # install numpy：安装 NumPy
  python3 -m pip install numpy
  ```

如果 `requirements.txt` 可用：

```bash
# -m pip install -r：从 requirements.txt 安装
# requirements.txt 第一行指定了 CPU 索引
python3 -m pip install -r requirements.txt
```

---

## 3. 运行

```bash
# 1. 生成数据，看形状
python3 toy_data.py

# 2. Tensor 操作
python3 tensor_ops.py

# 3. autograd
python3 autograd_demo.py

# 4. DataLoader
python3 dataset_demo.py

# 5. 训练小模型
python3 train_tiny.py
```

`train_tiny.py` 预期输出类似：

```text
epoch 01 | loss=0.6xxx | val_acc=0.8xx
...
epoch 20 | loss=0.1xxx | val_acc=0.9xx
saved tiny_model.pt
```

具体数字会因随机种子/环境略有差异；趋势应该是 loss 下降、准确率上升。

---

## 4. 测试

```bash
# -m unittest：运行标准库测试框架
# discover：自动发现测试
# -s tests：从 tests/ 目录开始
# -v：verbose，输出每个用例
python3 -m unittest discover -s tests -v
```

测试覆盖：

- 数据 shape/dtype/seed 可复现
- DataLoader batch 数和最后一批大小
- `x^2` 在 x=2 的梯度 = 4
- 一步训练后参数确实变化
- 一个 epoch 的 loss/accuracy 在合法范围

---

## 5. 关键概念

### 5.1 `requires_grad`

```python
x = torch.tensor(2.0, requires_grad=True)
y = x**2
y.backward()       # dy/dx = 2x = 4
print(x.grad)      # tensor(4.)
```

只有 `requires_grad=True` 的叶子张量会保留 `.grad`。

### 5.2 梯度累加

PyTorch 默认把新梯度**加到** `.grad` 上，所以每步训练前：

```python
optimizer.zero_grad()   # 或 param.grad.zero_()
```

否则梯度会越来越大。

### 5.3 `train()` / `eval()` / `no_grad()`

- `model.train()`：训练模式（dropout 开启、batchnorm 用 batch 统计）。
- `model.eval()`：评估模式（dropout 关闭、batchnorm 用 running stats）。
- `torch.no_grad()`：不构建计算图，评估/推理时省内存。

### 5.4 DataLoader

```python
DataLoader(
    dataset,
    batch_size=32,     # 每批样本数
    shuffle=True,      # 每个 epoch 打乱
    num_workers=0,     # 2C2G 上用 0，避免多进程内存翻倍
)
```

---

## 6. 练习

1. 把 `noise` 调到 0.8，观察准确率变化。
2. 把 `batch_size` 改成 8/64，比较训练速度与 loss 曲线。
3. 把模型改成 `nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 2))`，看是否更好。
4. 用 `torch.save/load` 保存并重新加载 `state_dict`，验证预测一致。
5. 把 `train_one_epoch` 的 `optimizer.zero_grad()` 去掉，观察梯度/ loss 异常。
