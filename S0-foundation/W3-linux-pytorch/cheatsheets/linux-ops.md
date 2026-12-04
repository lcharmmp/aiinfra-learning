# Linux 操作清单一页纸（W3）

> 每个短选项都标出含义。遇到问题先按“进程/内存/磁盘/权限/网络”分类查。

---

## 进程

```bash
# ps aux：a 所有用户，u 用户格式，x 无终端进程
ps aux

# ps -ef：-e 所有进程，-f 完整格式（含 PPID）
ps -ef

# ps -eo：-e 所有，-o 自定义列
# --sort=-%mem：按内存降序；head -n 10 前 10 行
ps -eo pid,ppid,stat,%cpu,%mem,rss,comm --sort=-%mem | head -n 10

# pstree -p：树形进程 + PID
pstree -p

# top：实时；P 按 CPU，M 按内存，q 退出
top

# top -H：按线程显示（H = threads）
top -H

# jobs / bg / fg：shell 后台任务
jobs
bg %1
fg %1
```

状态：`R` 运行，`S` 可中断睡眠，`D` 不可中断睡眠，`Z` 僵尸，`T` 暂停。

---

## 内存

```bash
# free -h：-h 人类可读
free -h

# /proc/meminfo 关键项
grep -E 'MemTotal|MemAvailable|SwapTotal|SwapFree|Cached' /proc/meminfo

# vmstat 1 5：每秒采样，共 5 次
vmstat 1 5

# swapon --show：查看 swap
swapon --show

# OOM 日志：dmesg -T 人类可读时间，grep -i 忽略大小写
dmesg -T | grep -i oom
```

- RSS：常驻物理内存。
- VSZ：虚拟地址空间。
- page cache：文件缓存，可回收。
- available：应用真正可用内存。

---

## CPU / 负载

```bash
# uptime：1/5/15 分钟 load average
uptime

# nproc：CPU 核数
nproc

# 查看进程 CPU 亲和性；-p 指定 PID
taskset -p <PID>
```

---

## 信号

```bash
# -TERM（默认）：请求正常退出，可清理
kill -TERM <PID>

# -KILL：强制杀死，无法清理；最后手段
kill -KILL <PID>

# -0：只检查进程是否存在/权限
kill -0 <PID>
```

---

## 磁盘/文件

```bash
# df -h：文件系统空间
df -h

# du -sh：目录总占用；-s 汇总，-h 人类可读
du -sh .

# 找最大子目录；--max-depth=1 只看一层
du -h --max-depth=1 . | sort -h | tail -n 10

# find：-name 名字，-type f 文件，-size +10M 大于 10MB
find . -name "*.py" -type f

# find + xargs：-print0 用 NUL 分隔，xargs -0 接收
find . -name "*.tmp" -print0 | xargs -0 rm -v

# find -exec：{} 占位，\; 结束
find . -name "*.tmp" -exec rm -v {} \;

# grep：-r 递归，-n 行号，--include 限定文件
grep -rn "Experiment" . --include="*.py"

# tar：c 创建，z gzip，f 文件名；x 解包
tar -czf archive.tar.gz dir/
tar -xzf archive.tar.gz
```

---

## 权限

```bash
# ls -l：长格式；-i 显示 inode
ls -li

# stat：-c 自定义格式；%i inode，%h 硬链接数，%s 大小，%n 名字
stat -c '%i %h %s %n' file

# chmod：600 所有者读写；755 所有者读写执行，其他人读执行
chmod 600 file
chmod 755 script.sh
chmod +x script.sh

# chown：-R 递归
sudo chown -R root:root /path
```

```text
r=4 w=2 x=1
600 = rw-------
644 = rw-r--r--
700 = rwx------
755 = rwxr-xr-x
```

---

## 链接

```bash
# 硬链接：同一个 inode
ln original.txt hard.txt

# 软链接：-s symbolic，独立 inode
ln -s /path/to/original.txt soft.txt
```

| 类型 | inode | 删原文件 | 跨文件系统 | 指向目录 |
|---|---|---|---|---|
| 硬链接 | 相同 | 仍可用 | 不可以 | 不可以 |
| 软链接 | 不同 | broken | 可以 | 可以 |

---

## 网络/端口

```bash
# ss：-l 监听，-t TCP，-n 数字端口，-p 进程
ss -ltnp

# curl：-I 只看响应头；-o 保存文件
curl -I https://example.com
curl -o file.zip https://...

# ping：-c 4 发 4 个包
ping -c 4 example.com
```

---

## 脚本模板

```bash
#!/usr/bin/env bash
set -euo pipefail
# -e 失败退出；-u 未定义变量报错；-o pipefail 管道任一段失败即失败

TARGET="${1:-.}"   # 第一个参数，缺省 .

cleanup() {
    echo "cleanup"
}
trap cleanup EXIT   # 退出时执行

echo "target=$TARGET"
```

---

## 排查顺序

1. 进程在不在：`ps aux | grep <name>`
2. 资源够不够：`free -h`、`df -h`、`top`
3. 端口通不通：`ss -ltnp`
4. 权限对不对：`ls -l`、`stat`
5. 日志有没有：`tail -f`、`journalctl -u <service>`、`dmesg`
