#!/bin/bash

# 读取进程 ID
if [ -f /tmp/my_script.pid ]; then
    kill $(cat /tmp/my_script.pid)  # 关闭 Python 程序
    rm /tmp/my_script.pid  # 删除进程 ID 文件
    echo "程序已关闭。"
else
    echo "没有找到进程 ID 文件，程序可能未运行。"
fi