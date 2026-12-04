# Day 2 · Linux 文件系统 / 权限 / Shell 脚本

> 阶段：S0 地基期 · W3 第 2 天
> 日期：2026-12-01（周二）
> 今日交付：完成 Linux 操作清单的“文件系统/权限/脚本”部分；能写一个小脚本

---

## 0. 今日路线

| 时间 | 内容 | 产出 |
|---|---|---|
| 0:00 - 0:15 | 回顾进程/内存 | 口述 RSS/VSZ |
| 0:15 - 1:00 | inode、硬链接/软链接、`df/du` | 能解释磁盘占用 |
| 1:00 - 1:40 | `find/xargs/grep/tar` | 能组合命令 |
| 1:40 - 2:20 | 权限、`chmod/chown/stat` | 能排查 Permission denied |
| 2:20 - 3:00 | Shell 脚本 + `disk_report.sh` | 脚本能跑 |
| 3:00 - 4:00 | 补课 + 复盘问答 | 今日复盘 |

---

## 1. inode、硬链接、软链接

### 1.1 inode

文件在磁盘上由两部分组成：

- **inode**：元数据（权限、所有者、大小、时间、数据块位置），不含文件名。
- **目录项**：文件名 -> inode 号的映射。

```bash
# stat：显示文件元信息
# -c '%i %h %s %n'：自定义格式
#   %i = inode 号，%h = 硬链接数，%s = 字节大小，%n = 文件名
stat -c '%i %h %s %n' README.md
```

### 1.2 硬链接 vs 软链接

```bash
# ln：link
# 不加 -s：硬链接；两个文件名指向同一个 inode
ln original.txt hardlink.txt

# -s：symbolic，软链接（符号链接）；类似快捷方式
ln -s /path/to/original.txt softlink.txt

# ls -li：-l 长格式，-i 显示 inode 号
ls -li original.txt hardlink.txt softlink.txt
```

区别：

| 类型 | inode | 删除原文件 | 跨文件系统 | 指向目录 |
|---|---|---|---|---|
| 硬链接 | 相同 | 仍然可访问 | 不可以 | 不可以（通常） |
| 软链接 | 不同 | 变成 broken link | 可以 | 可以 |

---

## 2. 磁盘占用：`df` 和 `du`

```bash
# df：disk free，文件系统级空间
# -h：human-readable
df -h

# du：disk usage，目录/文件占用
# -s：summary，只显示总计
# -h：human-readable
du -sh /root/aiinfra

# 找当前目录下最大的子目录
# --max-depth=1：只统计一层
du -h --max-depth=1 . | sort -h | tail -n 10
```

### 2.1 为什么 `df` 和 `du` 对不上

常见原因：

- 进程打开了已被删除的文件，inode 还被占用；`du` 看不到，`df` 仍算占用。
- 文件系统保留块（ext4 默认给 root 留 5%）。
- `du` 统计的是可见文件，`df` 统计的是块设备。

查被删除但仍被占用的文件：

```bash
# lsof：list open files
# +L1：link count < 1，通常是被删除但仍打开的文件
# 2>/dev/null：忽略权限错误
lsof +L1 2>/dev/null | head
```

没有 `lsof` 时，可以看 `/proc/<pid>/fd`。

---

## 3. 查找与批量处理

```bash
# find：按条件查找
# .：从当前目录开始
# -name "*.py"：文件名匹配
# -type f：只找普通文件
# -size +10M：大于 10MB（+ 表示大于）
find . -name "*.py" -type f

# -mtime +7：修改时间超过 7 天
find . -type f -mtime +7

# -exec：对每个结果执行命令
# {}：占位符；\;：结束（每个文件执行一次）
find . -name "*.tmp" -exec rm -v {} \;

# xargs：把标准输入变成命令行参数
# -0：用 NUL 分隔，配合 find -print0，能处理带空格的文件名
find . -name "*.tmp" -print0 | xargs -0 rm -v

# grep -r：递归搜索
# -n：显示行号
# --include="*.py"：只搜 Python 文件
grep -rn "Experiment" . --include="*.py"
```

`find -exec ... \;` vs `xargs`：

- `-exec ... \;`：每个文件启动一次命令，简单但慢。
- `-exec ... +`：批量传参，快。
- `xargs`：灵活，但要注意文件名空格；用 `-print0` + `-0`。

---

## 4. 权限

```bash
# ls -l：长格式
ls -l file

# chmod：change mode
# 600：所有者读写，组/其他人无权限
chmod 600 file

# 755：所有者读写执行，组/其他人读执行
chmod 755 script.sh

# +x：给所有用户加执行权限
chmod +x script.sh

# chown：change owner
# user:group：新所有者和组
# -R：递归
sudo chown -R root:root /path

# stat：看权限/所有者/inode
stat file
```

权限数字：

```text
r=4  w=2  x=1
600 = rw-------
644 = rw-r--r--
700 = rwx------
755 = rwxr-xr-x
```

目录的 `x` 权限表示“能进入/遍历”，没有 `x` 即使有 `r` 也进不去。

---

## 5. Shell 脚本

### 5.1 最小脚本

```bash
#!/usr/bin/env bash
# shebang：告诉系统用哪个解释器执行
# /usr/bin/env bash：在 PATH 里找 bash，比写死 /bin/bash 更可移植

set -euo pipefail
# -e：命令失败立即退出
# -u：使用未定义变量报错
# -o pipefail：管道中任意一段失败，整个管道失败

echo "hello"
```

### 5.2 变量与引号

```bash
NAME="qwen"
# 双引号：变量会展开
echo "hello, $NAME"

# 单引号：原样输出，不展开
echo 'hello, $NAME'

# 默认值：${1:-.} 表示“第一个参数为空则用 .”
TARGET="${1:-.}"
```

### 5.3 条件与循环

```bash
if [ -f "$TARGET" ]; then
    echo "是文件"
elif [ -d "$TARGET" ]; then
    echo "是目录"
else
    echo "不存在"
fi

for file in *.py; do
    echo "$file"
done
```

### 5.4 退出码

```bash
# $?：上一条命令的退出码；0 成功，非 0 失败
ls /not-exist
echo "exit code: $?"

# 显式退出
exit 0
```

### 5.5 `trap` 清理

```bash
cleanup() {
    echo "cleanup"
    rm -f /tmp/my-temp-file
}

# EXIT：脚本退出时执行 cleanup（正常/异常都执行）
trap cleanup EXIT
```

### 5.6 跑今天的脚本

```bash
# cd：进入 W3 目录
cd /root/aiinfra/S0-foundation/W3-linux-pytorch

# bash：执行脚本
# 第一个参数是要统计的目录
bash scripts/disk_report.sh .
```

脚本里用到的参数：

- `${1:-.}`：第一个参数，缺省为 `.`
- `du -sh`：总计
- `find -maxdepth 1 -mindepth 1 -type d -exec du -sh {} \;`
- `sort -h`：按人类可读大小排序
- `tail -n 10`：最后 10 行

---

## 6. Linux 操作清单

在 `cheatsheets/linux-ops.md` 里逐项打勾：

- [ ] 能用 `ps aux` / `top` 找到占内存最高的进程
- [ ] 能解释 RSS vs VSZ、page cache、swap
- [ ] 能用 `df -h` / `du -sh` 查磁盘
- [ ] 能解释 `df` 和 `du` 对不上的原因
- [ ] 能用 `find` + `xargs -0` 批量处理文件
- [ ] 能解释硬链接/软链接区别
- [ ] 能读懂 `ls -l` 权限并 `chmod`
- [ ] 能写带 `set -euo pipefail` 的脚本
- [ ] 能用 `trap` 做清理

---

## 7. 明日预告

Day 3 进入 PyTorch：

- 创建 venv，安装 CPU 版 PyTorch
- Tensor 创建、shape/dtype/device
- 索引、广播、matmul、reshape/view、cat/stack

---

## 8. 复盘问答

> 这些问题来自文件系统/权限/脚本。先自己答，再看解析。

### Q1. 硬链接和软链接怎么选？

- 硬链接：同一 inode 的另一个名字；删除原文件名仍可访问；不能跨文件系统，不能指向目录。适合“同一文件多个入口”。
- 软链接：独立 inode，内容是目标路径；可以跨文件系统/指向目录；目标删除后变成 broken link。适合“快捷方式/版本切换”。

```bash
ln original.txt hard.txt
ln -s /path/to/original.txt soft.txt
```

### Q2. `df` 显示磁盘满了，`du` 却找不到大文件，为什么？

常见：进程打开了已删除的文件，inode 仍被占用。

```bash
lsof +L1 2>/dev/null
```

处理：重启/让进程关闭文件；或 `: > /proc/<pid>/fd/<fd>` 清空（谨慎）。

### Q3. `find -exec ... \;` 和 `xargs` 有什么区别？

- `-exec ... \;`：每个文件执行一次命令，简单但慢。
- `-exec ... +`：批量传参，快。
- `xargs`：从 stdin 读参数，灵活；但文件名有空格会断，必须用 `-print0` + `xargs -0`。

### Q4. `chmod 777` 有什么问题？

`777` 让所有用户可读/写/执行：

- 安全风险：任何人都能改/执行。
- 掩盖权限设计问题。
- 共享目录可以，但不要给系统文件/脚本用。

按最小权限原则：文件 `644`，脚本 `755`，私钥 `600`，`.ssh` 目录 `700`。

### Q5. 为什么脚本要加 `set -euo pipefail`？

- `-e`：命令失败立即退出，避免“错了还继续跑”。
- `-u`：未定义变量报错，避免 `rm -rf "$DIR/"` 里 `$DIR` 为空造成灾难。
- `-o pipefail`：管道中任意一段失败，整个管道失败；默认只看最后一段。

注意：`-e` 不是万能的，某些命令在 `if`/`||` 里不会触发；写脚本时仍要检查关键步骤。

### Q6. 变量为什么一定要加引号？

```bash
# 如果 NAME 含空格/通配符，不加引号会被拆成多个参数
rm $FILE        # 危险
rm "$FILE"      # 安全
```

规则：变量展开一律加双引号，除非你明确需要分词/通配。

### Q7. `>/dev/null 2>&1` 是什么意思？

- `>/dev/null`：标准输出丢弃。
- `2>&1`：标准错误重定向到标准输出（此时也是 /dev/null）。

顺序很重要：`2>&1 >/dev/null` 只丢弃 stdout，stderr 仍到终端。

### Q8. 怎么安全地写临时文件？

```bash
# mktemp：创建唯一临时文件/目录
tmp_dir=$(mktemp -d)
trap 'rm -rf "$tmp_dir"' EXIT
```

不要用固定路径 `/tmp/my-temp`，并发时会冲突/被攻击。
