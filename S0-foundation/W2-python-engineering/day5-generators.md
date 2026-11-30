# Day 5 · 迭代器与生成器

> 阶段：S0 地基期 · W2 第 5 天
> 日期：2026-11-27（周五）
> 今日交付：storage 的 `iter_all()`、service 的 `iter_experiments()`、CLI list 用生成器；JSONL 流式读取示例

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾上下文管理器 | 口述 `with` 的作用 |
| 0:15 - 1:00 | Iterable/Iterator、`iter/next/StopIteration` | 手写生成器 |
| 1:00 - 1:40 | 生成器表达式、`yield from`、`islice` | 跑通示例 |
| 1:40 - 2:20 | JSONL 流式读取 + 流水线 | 理解“逐行处理” |
| 2:20 - 2:50 | 项目加 `iter_all/iter_experiments` | 真实调用 |
| 2:50 - 3:00 | 跑测试 + 提交 | 全绿 + commit |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. Iterable 和 Iterator

- **Iterable**：可以被 `for` 遍历的对象，实现 `__iter__`。
- **Iterator**：既是 Iterable，又实现 `__next__`；每次 `next()` 返回下一个值，耗尽抛 `StopIteration`。

```python
values = [1, 2, 3]       # list 是 Iterable，不是 Iterator
iterator = iter(values)  # 用 iter() 拿到 Iterator

print(next(iterator))    # 1
print(next(iterator))    # 2
print(next(iterator))    # 3
print(next(iterator))    # StopIteration
```

`for` 循环本质上就是：

```python
iterator = iter(values)
while True:
    try:
        value = next(iterator)
    except StopIteration:
        break
    print(value)
```

---

## 2. 生成器函数

用 `yield` 的函数是生成器函数；调用它不会立即执行函数体，而是返回生成器：

```python
def count_up_to(limit: int):
    current = 0
    while current < limit:
        yield current       # 产出当前值，暂停在这里
        current += 1        # 下次 next() 从这里继续


numbers = count_up_to(3)
print(next(numbers))   # 0
print(next(numbers))   # 1
print(next(numbers))   # 2
# 再 next() -> StopIteration
```

关键：

- `yield` 会暂停函数，保存局部变量和执行位置。
- 下次 `next()` 从暂停处继续。
- 函数返回时自动抛 `StopIteration`。

---

## 3. 生成器表达式

```python
squares = (x * x for x in range(5))
```

- 语法像列表推导，但用圆括号。
- 不会一次性创建列表；每次迭代计算一个值。
- 只能遍历一次。

取前 N 个：

```python
from itertools import islice

first_three = list(islice(squares, 3))
```

`islice` 是“生成器版切片”，不会把整个序列读进内存。

---

## 4. `yield from`

```python
def chain(*iterables):
    for iterable in iterables:
        yield from iterable
```

`yield from iterable` 等价于：

```python
for item in iterable:
    yield item
```

但更简洁，也能正确传递 `send()`/异常（W2 不展开）。

---

## 5. JSONL 流式读取

JSON 数组格式需要先把整个文件解析成 list；JSONL（每行一个 JSON 对象）可以逐行读：

```python
import json
from pathlib import Path


def write_jsonl(path: Path, records):
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def iter_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)
```

流水线：

```python
def high_accuracy(records):
    for record in records:
        if record["accuracy"] >= 0.9:
            yield record


def model_names(records):
    for record in records:
        yield record["model"]


pipeline = model_names(high_accuracy(iter_jsonl(path)))
for name in pipeline:
    print(name)
```

每一步都是生成器，内存里只保留当前记录。

---

## 6. 项目改造

### 6.1 storage 加 `iter_all`

```python
from collections.abc import Iterator


def iter_all(self) -> Iterator[Experiment]:
    """逐条产出实验记录。"""
    for experiment in self._read_all():
        yield experiment
```

注意：`_read_all` 仍然一次性读取 JSON；`iter_all` 只是“逐条产出”，不是“逐条解析磁盘”。真正的流式要 JSONL（示例里演示）。

### 6.2 service 加 `iter_experiments`

```python
def iter_experiments(self) -> Iterator[Experiment]:
    return self.store.iter_all()
```

### 6.3 CLI list 用生成器

```python
count = 0
for experiment in service.iter_experiments():
    print(experiment.summary())
    count += 1
```

好处：

- 调用方不需要先拿到完整列表。
- 以后换成流式存储（JSONL/数据库游标）时，CLI 不用改。

---

## 7. 跑示例

```bash
# cd：进入 W2 目录
cd /root/aiinfra/S0-foundation/W2-python-engineering

# 运行生成器示例
python3 examples/day5_generators.py
```

示例覆盖：生成器函数、`next/StopIteration`、生成器表达式、`islice`、`yield from`、JSONL 流水线、内存对比、生成器一次性。

---

## 8. 跑测试与提交

```bash
# 回到项目
cd /root/aiinfra/S0-foundation/W2-python-engineering/project

# 全部测试
# -m：运行模块；unittest：测试框架
# discover：自动发现；-s tests：从 tests/ 开始；-v：verbose
python3 -m unittest discover -s tests -v
```

重点测试：`test_iter_all`（`next` 两次 + `StopIteration`）、`test_iter_experiments`。

提交：

```bash
# git add：暂存 storage/service/cli/tests
git add exp_tracker/storage.py exp_tracker/service.py exp_tracker/cli.py tests/

# git commit：提交
# -m：提交说明
git commit -m "feat: add generator-based iter_all and use it in CLI"
```

---

## 9. 明日预告

Day 6 logging + argparse：

- logging 级别/格式/handler
- `logger.exception`
- `--verbose` 控制 DEBUG
- argparse 子命令 `add/list/find/delete/summary`
- CLI 测试

---

## 10. 复盘问答

> 这些问题来自生成器练习。先自己答，再看解析。

### Q1. 生成器为什么省内存？

列表要保存所有元素；生成器只保存“当前状态 + 执行位置”。

```python
large_list = [x for x in range(100_000)]   # 保存 10 万个 int
large_gen = (x for x in range(100_000))    # 只保存当前值/迭代器
```

但注意：

- 生成器只能遍历一次。
- 如果最后要 `list(gen)`，内存还是会涨回去。
- 生成器适合“流式处理、不需要回头访问”的场景。

### Q2. 生成器只能用一次吗？

是。生成器迭代结束后就耗尽：

```python
gen = (x for x in range(3))
print(list(gen))   # [0, 1, 2]
print(list(gen))   # []
```

需要重复遍历时：

- 重新创建生成器。
- 用列表/元组缓存。
- 用 `itertools.tee`（会缓存，内存换灵活性）。

### Q3. 生成器函数里 `return` 有用吗？

有用，但语义是“结束生成器”，不是返回值：

```python
def gen():
    yield 1
    return
    yield 2   # 不会执行


print(list(gen()))   # [1]
```

`return value` 会让 `StopIteration.value` 带上值，但普通 `for` 循环拿不到；W2 不需要。

### Q4. `yield from` 和 `for ... yield` 有什么区别？

大部分场景等价；`yield from` 更简洁，并且会正确传递 `send()`、`throw()`、`close()`。W2 只需要知道它能“串接可迭代对象”。

### Q5. 什么时候不该用生成器？

- 需要随机访问（`gen[3]`）：生成器不支持下标。
- 需要多次遍历：生成器一次性。
- 需要 `len()`：生成器没有长度。
- 数据量很小：列表更简单，生成器反而增加理解成本。

工程判断：**数据大/流式/流水线用生成器；小数据/需要反复访问用列表**。

### Q6. `iter_all` 真的流式吗？

不是。W2 的 `iter_all` 底层仍然调用 `_read_all()`，先把整个 JSON 读进内存，再逐条 `yield`。

它流式的是“处理/消费”这一层：

- 调用方可以提前 `break`，不必等全部处理完。
- CLI 可以逐条打印，不用先构建新列表。

真正的磁盘流式需要 JSONL/数据库游标/`ijson`。Day 5 示例的 `iter_jsonl` 演示了逐行读取。

### Q7. 生成器里的文件什么时候关闭？

```python
def iter_jsonl(path):
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)
```

生成器被完整消费/`close()`/垃圾回收时，`with` 退出，文件关闭。

风险：如果调用方拿到生成器后一直不消费，文件会保持打开。工程上：

- 用 `with` 包住生成器的消费。
- 或显式 `gen.close()`。
- 不要让生成器长期悬挂。

### Q8. `list_all` 和 `iter_all` 应该都保留吗？

可以都保留：

- `list_all`：需要 `len()`、排序、随机访问、多次遍历时用。
- `iter_all`：只遍历一次、数据大、流式处理时用。

W2 的 CLI list 用 `iter_all`；summary 需要遍历两次（max + sum），用 `list_all` 更简单。不要为了“都用生成器”把代码变复杂。
