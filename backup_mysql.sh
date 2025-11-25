#!/bin/bash

# MySQL数据库的用户名、密码和数据库名
USER="zyl"
PASSWORD="123456"
DATABASE="stock"

# 备份保存的目录
BACKUP_DIR="/home/lighthouse/repos/db_backup"
DATE=$(date +"%Y%m%d%H%M")

# 创建备份目录如果不存在
mkdir -p "${BACKUP_DIR}"

# 备份的文件名，如：数据库名_日期.sql
BACKUP_FILE="${BACKUP_DIR}/${DATABASE}_${DATE}.sql"

# 使用mysqldump命令备份数据库
mysqldump -u "${USER}" -p"${PASSWORD}" "${DATABASE}" > "${BACKUP_FILE}"

# 检查备份是否成功
if [ $? -eq 0 ]; then
  echo "Backup successful: ${BACKUP_FILE}"
else
  echo "Backup failed!"
  exit 1
fi

# 可选：删除超过x天的旧备份
#find "${BACKUP_DIR}" -type f -name "${DATABASE}_*.sql" -mtime +7 -exec rm {} \;
