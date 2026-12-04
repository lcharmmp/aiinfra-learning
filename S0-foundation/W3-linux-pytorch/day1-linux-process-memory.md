# Day 1 · Linux 进程 / 线程 / 内存

> 阶段：S0 地基期 · W3 第 1 天
> 日期：2026-11-30（周一）
> 今日交付：能看懂 `ps/top/free` 的输出；完成 Linux 操作清单的“进程/内存”部分

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:20 | 进程/线程模型、PID/PPID/状态 | 口述进程状态 |
| 0:20 - 1:10 | `ps/top/pstree` 看进程 | 能定位占内存的进程 |
| 1:10 - 2:00 | 内存：RSS/VSZ/page cache/swap/OOM | 能解释 `free -h` |
| 2:00 - 2:40 | 信号、nice、jobs、nohup | 能安全结束进程 |
| 2:40 - 3:00 | 跑 `scripts/linux_probe.sh` | 记录输出 |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. 进程和线程

### 1.1 进程是什么

进程是**正在运行的程序实例**，拥有：

- 独立的虚拟地址空间
- PID（进程 ID）
- 父进程 PPID
- 打开的文件描述符
- 信号处理、环境变量、工作目录

线程是进程内的执行单元，**共享**同一进程的地址空间和文件描述符。Linux 内核调度的是线程（task），进程更像“一组线程 + 资源”的容器。

```text
进程
├── 主线程
├── 线程 1
└── 线程 2
```

### 1.2 进程状态

`ps` 的 `STAT` 列常见值：

| 状态 | 含义 |
|---|---|
| `R` | running/runnable，正在跑或等 CPU |
| `S` | interruptible sleep，等事件（最常见） |
| `D` | uninterruptible sleep，通常等 I/O；`kill -9` 也可能杀不掉 |
| `Z` | zombie，已退出但父进程还没回收 |
| `T` | stopped，被信号暂停（如 Ctrl+Z） |
| `I` | idle kernel thread |

### 1.3 看进程

```bash
# ps：process status
# aux：
#   a = 显示所有用户的进程
#   u = 用户友好格式（USER/PID/%CPU/%MEM/VSZ/RSS/COMMAND）
#   x = 包含没有控制终端的进程
ps aux

# -e：所有进程
# -f：full format，显示 PPID、启动时间、完整命令
ps -ef

# pstree：以树形显示进程父子关系
# -p：显示 PID
pstree -p

# top：实时进程/资源监控
# 交互：P 按 CPU 排序，M 按内存排序，q 退出
top
```

### 1.4 看线程

```bash
# top -H：把每个线程单独显示（H = threads）
top -H

# ps -eLf：-L 显示线程（LWP）；-e 所有进程，-f 完整格式
ps -eLf | head -n 20
```

---

## 2. 内存

### 2.1 虚拟内存 vs 物理内存

- **虚拟内存（VSZ）**：进程认为自己能用的地址空间，可能远大于物理内存。
- **常驻内存（RSS）**：进程当前真正占用的物理内存（不含被换出的页）。
- **page cache**：内核缓存的文件数据，属于“可回收内存”，不是进程泄漏。
- **swap**：物理内存不够时，把不常用页换到磁盘；换入换出频繁会“thrashing”。

### 2.2 `free -h`

```bash
# free：内存使用
# -h：human-readable，用 GiB/MiB 显示
free -h
```

典型输出：

```text
               total        used        free      shared  buff/cache   available
Mem:           1.7Gi       1.1Gi        89Mi       5.0Mi       567Mi       477Mi
Swap:          4.0Gi       258Mi       3.7Gi
```

重点看 `available`（应用真正还能用的内存），不要只看 `free`。`buff/cache` 大部分可回收。

### 2.3 `/proc/meminfo`

```bash
# /proc/meminfo：内核内存统计
# head -n 10：只看前 10 行
head -n 10 /proc/meminfo

# 只看关键项
# grep -E：扩展正则，匹配多个键
grep -E 'MemTotal|MemAvailable|SwapTotal|SwapFree|Cached' /proc/meminfo
```

### 2.4 `vmstat`

```bash
# vmstat：virtual memory statistics
# 1：每秒采样一次
# 5：共采样 5 次
vmstat 1 5
```

看 `si`/`so`（swap in/out）：持续非 0 说明内存压力大。

### 2.5 OOM killer

物理内存 + swap 都耗尽时，内核会选一个进程杀掉（OOM killer）。日志：

```bash
# dmesg：内核日志
# -T：显示人类可读时间
# grep -i oom：忽略大小写匹配 oom
dmesg -T | grep -i oom
```

2C2G 上跑 PyTorch 时，OOM 的常见原因：

- 一次加载太多数据
- `num_workers > 0` 导致多进程复制数据
- batch_size 太大
- 同时开多个 Python 进程

---

## 3. CPU 与负载

```bash
# uptime：运行时间 + 1/5/15 分钟 load average
uptime

# nproc：CPU 核数
nproc

# 看某个进程的 CPU 亲和性
# -p：pid
taskset -p <PID>
```

load average 不是“CPU 使用率”，而是“可运行 + 不可中断睡眠”的平均任务数。2 核机器上：

- `1.0` 左右：基本跑满
- `2.0`：所有核都有任务，开始排队
- 远大于 2：严重排队

---

## 4. 进程控制

### 4.1 信号

```bash
# kill：向进程发送信号
# -TERM（默认）：请求进程正常退出，进程可以清理
kill -TERM <PID>

# -KILL：强制杀死，进程无法清理；最后手段
kill -KILL <PID>

# -0：不发送信号，只检查进程是否存在/权限
kill -0 <PID>
```

顺序：先 `TERM`，等几秒，再 `KILL`。不要一上来 `-9`。

### 4.2 前后台

```bash
# Ctrl+Z：暂停当前前台进程（发 SIGTSTP）
# jobs：列出当前 shell 的后台/暂停任务
jobs

# bg %1：把 1 号任务放到后台继续
bg %1

# fg %1：把 1 号任务调回前台
fg %1
```

### 4.3 `nohup`

```bash
# nohup：忽略 SIGHUP，SSH 断开后继续跑
# > train.log：标准输出覆盖写入
# 2>&1：标准错误合并到标准输出
# &：放到后台
nohup python train.py > train.log 2>&1 &
```

长时间任务更推荐 tmux（可以回去看屏幕）。

---

## 5. 2C2G 的现实约束

| 操作 | 风险 | 建议 |
|---|---|---|
| `import torch` | 几百 MB 内存 | 一次只跑一个 Python 进程 |
| `DataLoader(num_workers>0)` | 每个 worker 复制数据 | W3 用 `num_workers=0` |
| 大 batch | 激活/梯度占内存 | 小 batch，先跑通 |
| 同时开训练/浏览器/编辑器 | 抢内存 | 训练时关掉重进程 |
| 不开 swap | 直接 OOM | 当前已有 4G swap，保留 |

看当前占用最高的进程：

```bash
# ps -eo：自定义列
# --sort=-%mem：按内存降序
# head -n 10：前 10 行
ps -eo pid,ppid,stat,%cpu,%mem,rss,comm --sort=-%mem | head -n 10
```

---

## 6. 跑自检脚本

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# bash：用 bash 执行脚本
bash scripts/linux_probe.sh
```

把输出里的关键数字记到 `notes/2026-11-30.md` 的“待我填写的笔记”：

```text
MemTotal / MemAvailable / SwapTotal：
占内存最高的 3 个进程：
CPU 核数 / load average：
磁盘可用：
```

---

## 7. 明日预告

Day 2 文件系统/权限/脚本：

- inode、硬链接 vs 软链接
- `df/du/find/xargs/tar`
- 权限数字、`chmod/chown/stat`
- `set -euo pipefail`、变量引用、循环、`trap`

---

## 8. 复盘问答

> 这些问题来自进程/内存。先自己答，再看解析。

### Q1. 进程和线程到底怎么选？

- 多进程：隔离性好，一个崩了不影响其他；但内存开销大、IPC 复杂。Python 里适合 CPU 密集（绕开 GIL）或需要隔离的任务。
- 多线程：共享内存、创建快；但需要锁，Python 有 GIL，CPU 密集多线程不一定加速。适合 I/O 密集。
- 协程：单线程内高并发 I/O；不是 OS 线程。

W3 的 DataLoader `num_workers` 是多进程；2C2G 上设为 0，避免内存翻倍。

### Q2. 僵尸进程是什么？怎么处理？

子进程已退出，但父进程还没 `wait()` 回收，内核保留它的退出状态（PID/退出码），这就是僵尸（`Z`）。

- 僵尸本身不占内存/CPU，但占 PID。
- 处理：让父进程 `wait()`/`waitpid()`；父进程不处理时，杀掉父进程，僵尸会被 init 收养并回收。
- `kill -9` 杀僵尸没用：它已经死了。

### Q3. load average 高就一定是 CPU 忙吗？

不一定。load average 统计“可运行 + 不可中断睡眠（D 状态）”的任务。大量磁盘 I/O 也会让 load 升高，即使 CPU 很闲。

看三者结合：

- `top` 的 `%Cpu(s)`：用户/系统/空闲
- `vmstat` 的 `r`/`b`：运行队列/阻塞进程
- `iostat`/`iotop`：磁盘压力

### Q4. RSS 和 VSZ 有什么区别？看哪个？

- VSZ：虚拟地址空间大小，可能包含未分配/未访问的页，远大于实际。
- RSS：常驻物理内存，反映“现在真正占了多少”。

看内存占用用 RSS；看是否泄漏可以观察 RSS 随时间增长。VSZ 很大不一定有问题（例如 JVM/线程栈预留）。

### Q5. swap 开了是不是就不会 OOM？

不是。swap 只是把不常用页换到磁盘，速度慢几个数量级。频繁换入换出（thrashing）会让系统卡死；swap 也有限。OOM killer 仍可能在内存+swap 都耗尽时触发。

2C2G 上 swap 是缓冲，不是扩容。

### Q6. OOM killer 会杀谁？怎么避免？

内核根据 `oom_score`（内存占用、进程重要性等）选择。通常杀占用内存最大的进程，但不保证。

避免：

- 减小 batch/数据量
- `num_workers=0`
- 不要同时跑多个重进程
- 用流式读取，不要一次 `list()` 全部数据
- 监控 `free -h` 的 available

### Q7. `kill -9` 和 `kill -15` 有什么区别？为什么先 15？

- `-15`（SIGTERM）：请求退出，进程可以保存 checkpoint、关闭文件、清理临时文件。
- `-9`（SIGKILL）：内核直接杀死，进程没有机会清理；可能留下半写文件/锁。

顺序：`TERM` → 等待 → `KILL`。只有进程卡死/不响应时才用 `-9`。

### Q8. page cache 占了很多内存，是泄漏吗？

不是。page cache 是内核缓存的文件数据，属于可回收内存。应用需要内存时，内核会回收 cache。

看 `free -h` 的 `available`，不要看 `free` 很小就以为内存不够。
