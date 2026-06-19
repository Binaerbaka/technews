from db import get_conn

conn = get_conn()
c = conn.cursor()

c.execute("""
SELECT url
FROM news
LIMIT 10
""")

rows = c.fetchall()

for row in rows:
    print(row[0])

conn.close()