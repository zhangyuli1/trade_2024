执行检测脚本:
python3 trade.py > output.txt &
disown

备份数据库:
backup_mysql.sh

主要方案:
adata + clickhouse, 结果保存在本地, 通过邮件发送信息;