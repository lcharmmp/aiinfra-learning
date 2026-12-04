#!/usr/bin/env bash
# =============================================================================
# W3 Linux 自检脚本：进程 / 内存 / 磁盘 / 端口
# =============================================================================
# 用法：
#   bash scripts/linux_probe.sh
#
# 脚本只读，不安装、不修改任何东西。
# 每个命令的参数都在注释里解释。
# =============================================================================

set -u   # 使用未定义变量时报错；不用 set -e，某个命令缺失时继续检查

echo "============================================================"
echo " W3 Linux 自检"
echo " 时间: $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "============================================================"

echo
echo "[1] 当前用户与系统"
echo "------------------------------------------------------------"

# id：显示当前用户的 UID/GID/所属组
id

# uname -a：打印内核、主机名、架构等全部信息
uname -a

# nproc：number of processors，可用 CPU 核数
echo "CPU 核数: $(nproc)"

echo
echo "[2] 内存与 swap"
echo "------------------------------------------------------------"

# free -h：显示内存/swap 使用量；-h = human-readable
free -h

# swapon --show：列出已启用的 swap 设备/文件
# 没有输出说明未启用 swap
swapon --show 2>/dev/null || true

# /proc/meminfo：内核内存统计；head -n 8 只看前 8 行
echo
echo "/proc/meminfo 前 8 行:"
head -n 8 /proc/meminfo

echo
echo "[3] 占用内存最高的进程"
echo "------------------------------------------------------------"

# ps：process status
# -e：所有进程
# -o：自定义输出列
#   pid=进程号, ppid=父进程号, stat=状态, %cpu=CPU 占用,
#   %mem=内存占用, rss=常驻内存(KB), comm=命令名
# --sort=-%mem：按内存占用降序（负号表示降序）
# head -n 12：只显示前 12 行
ps -eo pid,ppid,stat,%cpu,%mem,rss,comm --sort=-%mem | head -n 12

echo
echo "[4] 磁盘"
echo "------------------------------------------------------------"

# df -h .：当前目录所在文件系统的空间；-h = human-readable
df -h .

# du -sh .：当前目录总占用；-s = summary，-h = human-readable
du -sh .

echo
echo "[5] 监听端口"
echo "------------------------------------------------------------"

if command -v ss >/dev/null 2>&1; then
    # ss：socket statistics
    # -l：listening，只看监听中的
    # -t：TCP
    # -n：numeric，显示数字端口而不是服务名
    # -p：process，显示进程（可能需要 root）
    ss -ltnp
else
    echo "ss 未安装；可改用 netstat -ltnp"
fi

echo
echo "============================================================"
echo " 自检完成。把关键输出记到当天的日期 note 里。"
echo "============================================================"
