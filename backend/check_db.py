from db import get_conn

conn = get_conn()
c = conn.cursor()

c.execute("""
SELECT
    id,
    title_cn,
    source,
    category
FROM news
ORDER BY id DESC
LIMIT 20
""")

rows = c.fetchall()

for row in rows:
    print(row)

conn.close()