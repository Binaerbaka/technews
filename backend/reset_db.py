from db import get_conn

conn = get_conn()
c = conn.cursor()

c.execute("DELETE FROM news")

conn.commit()
conn.close()

print("数据库已清空")