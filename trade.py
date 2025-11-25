import mysql.connector
import adata
from datetime import datetime
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def createTable(connection, query):
    cursor = connection.cursor()
    try:
        cursor.execute(query)
        print("Table created successfully")
    except Error as e:
        print(f"Error: '{e}'")

def InsertData(connection, query, data):
    cursor = connection.cursor()
    try:
        cursor.execute(query, data)
        connection.commit()
        print("Data inserted successfully")
    except Error as e:
        print(f"Error: '{e}'")
        connection.rollback()

def InsertInitData(concept_table, dfcf_concept_table):
    # get all concept
    concept = adata.stock.info.all_concept_code_east()
    #print(concept)
    print("insert data to concept table...")
    # insert data to dfcf concept
    for row in range(454):
        index_code = concept['index_code'][row]
        # check index_code in map
        if index_code in useless_concept_map:
            print(f"{index_code} in useless concept map, is {useless_concept_map[index_code]}")
        else:
            # concept hangqing
            concept_hq = adata.stock.market.get_market_concept_current_east(index_code)

            insert_data_query = f"INSERT INTO {concept_table} (index_code, name, amount, volume, change_pct, trade_time) VALUES (%s, %s, %s, %s, %s, %s)"
            data_to_insert = (index_code, concept['name'][row], concept_hq['amount'].iat[0], concept_hq['volume'].iat[0], concept_hq['change_pct'].iat[0], concept_hq['trade_time'].iat[0])
            print(data_to_insert)
            InsertData(client, insert_data_query, data_to_insert)

            insert_data_query = f"INSERT INTO {dfcf_concept_table} (index_code, name) VALUES (%s, %s)"
            data_to_insert = (index_code, concept['name'][row])
            InsertData(client, insert_data_query, data_to_insert)


def send_email(subject, body, to_email):
    # 邮件发送者和接收者
    from_email = "18101690680@163.com"  # 替换为你的 163 邮箱
    password = "GPtkWsfBghVKL5af"  # 替换为你的 163 邮箱密码

    # 创建邮件对象
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject

    # 添加邮件内容
    msg.attach(MIMEText(body, 'plain'))

    try:
        # 连接到SMTP服务器
        server = smtplib.SMTP_SSL('smtp.163.com', 465)  # 使用 SSL 连接
        server.login(from_email, password)  # 登录
        server.send_message(msg)  # 发送邮件
        print("邮件发送成功！")
    except Exception as e:
        print(f"邮件发送失败: {e}")
    finally:
        server.quit()  # close connect

# 获取当前日期
now = datetime.now()  # get current time
day = now.strftime("%m%d")
print(day)

concept_table_name = "concepts_" + day
dfcf_concept_table_name = "dfcf_concepts_" + day
concept_table = """
CREATE TABLE IF NOT EXISTS %s (
        index_code VARCHAR(255),
        name VARCHAR(255),
        amount FLOAT,
        volume FLOAT,
        change_pct DECIMAL(5, 2),
        trade_time DATETIME,
        PRIMARY KEY (index_code)
    ) ENGINE = InnoDB;
"""%(concept_table_name)

dfcf_concept_table = """
CREATE TABLE IF NOT EXISTS %s (
    index_code VARCHAR(255),
    name VARCHAR(255),
    PRIMARY KEY (index_code)
) ENGINE = InnoDB;
"""%(dfcf_concept_table_name)

# put useless concept in map
useless_concept_map = {
    'BK0596': '融资融券',
    'BK0867': '富时罗素',
    'BK0879': '标准普尔',
    'BK0804': '深股通',
    'BK0707': '沪股通',
    'BK0821': 'MSCI中国',
    'BK0742': '创业板综',
    'BK0683': '国企改革',
    'BK0552': '机构重仓',
    'BK0571': '预盈预增',
    'BK0570': '预亏预减',
    'BK0854': '华为概念',
    'BK0800': '人工智能',
    'BK0568': '深成500',
    'BK0500': 'HS300_',
    'BK0701': '中证500',
    'BK0549': '深圳特区',
    'BK0594': '长江三角',
    'BK1005': '专精特新',
    'BK1050': '昨日涨停_含一字',
    'BK1051': '昨日连板_含一字',
    'BK0816': '昨日连板',
    'BK1139': '中特估',
    'BK0528': '转债标的',
    'BK0705': '上证380',
    'BK0612': '上证180_',
    'BK0743': '深证100R'
}

if __name__ == "__main__":
    # 创建连接
    client = mysql.connector.connect(
        host='localhost',        # 数据库主机地址
        user='zyl',    # 数据库用户名
        password='123456', # 数据库密码
        database='stock'  # 数据库名称
    )

    # 创建游标
    cursor = client.cursor()

    now = datetime.now()  # get current time
    current_time = now.strftime("%H:%M")  # format to HH:MM
    # check current time in [00:00, 9:25]
    if "00:00" <= current_time <= "9:25":
    # 每天 9 点 25 之前创建新表
        createTable(client, concept_table)
        createTable(client, dfcf_concept_table)

    table_is_empty = True
    sql = f"SELECT * FROM {concept_table_name}"
    cursor.execute(sql)  # 执行SQL命令
    line_res = cursor.fetchall()  # 若结果为空，设置 table_is_empty = True
    print(len(line_res))
    if len(line_res) > 0:
        table_is_empty = False
        print(table_is_empty)

    while True:
        # 每隔 5 分钟，创建一张新的行情表 concept_five_times，该表中的 amount 和 volume 是最近 5 分钟新增的量
        now = datetime.now()  # get current time
        #current_time = now.strftime("%m%d_%H%M")
        current_time = now.strftime("%H:%M")
        #print(current_time)
        if (current_time < "09:25") or ("11:30" <= current_time <= "13:00") or (current_time > "15:00"):
            #print(current_time)
            #print("free.......")
            continue

        current_time_1 = now.strftime("%m%d_%H%M")
        if "09:25" <= current_time <= "11:30" or "13:00" <= current_time <= "15:00":
            five_time_table = "concepts_" + current_time_1
            concept_five_times = """
            CREATE TABLE IF NOT EXISTS %s (
                    index_code VARCHAR(255),
                    name VARCHAR(255),
                    add_amount FLOAT,
                    add_change_pct DECIMAL(5, 2),
                    PRIMARY KEY (index_code)
            ) ENGINE = InnoDB;
            """%(five_time_table)
            createTable(client, concept_five_times)

        if table_is_empty:
            InsertInitData(concept_table_name, dfcf_concept_table_name)
            # concepts already insert data;
            table_is_empty = False

        sql = f"SELECT * FROM {dfcf_concept_table_name}"
        cursor.execute(sql)  # 执行SQL命令
        hq_res = cursor.fetchall()  # 从执行的查询中获取所有结果
        for idx, row in enumerate(hq_res):
            bk_code = row[0]
            bk_name = row[1]

            # get concept hangqing
            cur_concept_hq = adata.stock.market.get_market_concept_current_east(index_code = bk_code)
            amount = f"{float(cur_concept_hq['amount'].iloc[0] / 100000000):.2f}"
            volume = f"{float(cur_concept_hq['volume'].iloc[0] / 100000000):.2f}"
            pct = float(cur_concept_hq['change_pct'].iloc[0])

            # get old amount and change_pct
            sql = f"SELECT * FROM {concept_table_name} WHERE index_code = '{bk_code}'"
            cursor.execute(sql)  # 执行SQL命令
            concept_table_res = cursor.fetchall()  # 结果只有一行, 即 res[0]
            add_amount = float(amount) - concept_table_res[0][2]
            add_change_pct = pct - float(concept_table_res[0][4])

            # update concept_five_times
            insert_data_query = f"INSERT INTO {five_time_table} (index_code, name, add_amount, add_change_pct) VALUES (%s, %s, %s, %s)"
            data_to_insert = (bk_code, bk_name, add_amount, add_change_pct)
            InsertData(client, insert_data_query, data_to_insert)

            # update concepts
            sql = f"UPDATE {concept_table_name} SET amount = %s, volume = %s, change_pct = %s WHERE index_code = %s"
            data = (amount, volume, pct, bk_code)
            InsertData(client, sql, data)

        #now = datetime.now()  # get current time
        #current_time = now.strftime("%H:%M")  # format to HH:MM
        # check current time in [9:25, 10:30]
        if "09:25" <= current_time <= "11:30" or "13:00" <= current_time <= "15:00":
            # first select the concept of change_pct > 0 order by change_pct then order by amount
            sql = f"SELECT * FROM (SELECT * FROM {concept_table_name} ORDER BY amount DESC LIMIT 10) AS top_changes ORDER BY change_pct DESC"
            cursor.execute(sql)  # 执行SQL命令
            res = cursor.fetchall()  # 从执行的查询中获取所有结果

            email_result = "当天成交量排名:\n"
            for i in range(8):
                fields = list(res[i])
                print(fields)
                amount = fields[2]
                email_result += fields[1] + "," + str(amount) + "亿, " + str(fields[4]) + "%," + fields[5].strftime('%H:%M') + "\n"

            email_result += "\n5 分钟增量排名:\n"
            five_time_sql = f"SELECT * FROM (SELECT * FROM {five_time_table} ORDER BY add_amount DESC LIMIT 10) AS top_changes ORDER BY add_change_pct DESC"
            cursor.execute(five_time_sql)  # 执行SQL命令
            five_time_res = cursor.fetchall()  # 从执行的查询中获取所有结果
            for i in range(8):
                fields = list(five_time_res[i])
                print(fields)
                email_result += fields[1] + "," + str(fields[2]) + "亿, " + str(fields[3]) + "%" + "\n"

            #send result to qq email
            #print(email_result)
            send_email("program result ", email_result, "1101851805@qq.com")
        else:
            print("current time not in 9:25 ~ 10:30, break while")
            #break
        time.sleep(250)

    # 关闭游标和连接
    cursor.close()
    client.close()
