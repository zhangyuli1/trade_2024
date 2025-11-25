#!/bin/bash

# 启动 Python 程序
python3 trade.py &  # 将路径替换为你的 Python 脚本路径
echo "success!" >> sh.txt
echo $! > /tmp/my_script.pid  # 将进程 ID 保存到文件中
