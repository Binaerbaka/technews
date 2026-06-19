import sqlite3
from config import DB_PATH

def get_conn():
    conn = sqlite3.connect(DB_PATH)

    # ⭐ 关键：让查询结果变成“字典”
    conn.row_factory = sqlite3.Row

    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS news (
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        url TEXT UNIQUE,

        title_en TEXT,
        content_en TEXT,

        author TEXT,
        source TEXT,
        category TEXT,

        published_at TEXT,

        title_cn TEXT,
        content_cn TEXT,
        summary_cn TEXT,
        ai_analysis TEXT,

        keywords TEXT,

        image_url TEXT,

        view_count INTEGER DEFAULT 0,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # v3.0 新增列（逐列添加，已存在的跳过不报错）
    new_columns = [
        "keywords TEXT",
        "event_type TEXT",
        "impact_level INTEGER",
        "product_names TEXT",
        "sentiment TEXT",
        "concepts TEXT",
        "companies TEXT",
        "quality_score REAL",
        "difficulty TEXT",
        "region TEXT",
        "cluster_id TEXT",
        "hot_score REAL",
        "is_translated INTEGER DEFAULT 0",
        "original_lang TEXT DEFAULT 'en'",
        "is_top INTEGER DEFAULT 0",
        "is_breaking INTEGER DEFAULT 0",
        "reading_time INTEGER",
        "word_count INTEGER",
        "content_hash TEXT",
        "sensitive_score REAL DEFAULT 0.0",
        "sensitive_reason TEXT",
    ]
    for col_def in new_columns:
        try:
            c.execute(f"ALTER TABLE news ADD COLUMN {col_def}")
        except:
            pass

    conn.commit()
    conn.close()


def insert_news(data):

    conn = get_conn()
    c = conn.cursor()

    c.execute("""
    INSERT OR IGNORE INTO news(
        url, title_en, content_en, author, source, category,
        published_at, title_cn, content_cn, summary_cn, ai_analysis,
        image_url,
        event_type, impact_level, product_names, sentiment, concepts,
        companies, quality_score, difficulty, region,
        cluster_id, hot_score, is_translated, original_lang,
        is_top, is_breaking, reading_time, word_count, content_hash,
        sensitive_score, sensitive_reason
    )
    VALUES(
        ?,?,?,?,?,?,
        ?,?,?,?,?,
        ?,
        ?,?,?,?,?,
        ?,?,?,?,
        ?,?,?,?,
        ?,?,?,?,?,
        ?,?
    )
    """,(
        data["url"],
        data["title_en"],
        data["content_en"],
        data.get("author",""),
        data.get("source",""),
        data.get("category","General"),
        data.get("published_at",""),
        data.get("title_cn",""),
        data.get("content_cn",""),
        data.get("summary_cn",""),
        data.get("ai_analysis",""),
        data.get("image_url",""),
        data.get("event_type",""),
        data.get("impact_level", None),
        data.get("product_names",""),
        data.get("sentiment",""),
        data.get("concepts",""),
        data.get("companies",""),
        data.get("quality_score", None),
        data.get("difficulty",""),
        data.get("region",""),
        data.get("cluster_id",""),
        data.get("hot_score", None),
        data.get("is_translated", 0),
        data.get("original_lang","en"),
        data.get("is_top", 0),
        data.get("is_breaking", 0),
        data.get("reading_time", 0),
        data.get("word_count", 0),
        data.get("content_hash",""),
        data.get("sensitive_score", 0.0),
        data.get("sensitive_reason", "")
    ))

    conn.commit()
    conn.close()


def get_news(page=1, page_size=10, category=None):
    conn = get_conn()
    c = conn.cursor()

    offset = (page - 1) * page_size

    if category:
        cats = [c.strip() for c in category.split(",") if c.strip()]
        placeholders = ",".join(["?"] * len(cats))
        query = f"""
SELECT
    id, url, title_cn, summary_cn, source, category, region,
    published_at, image_url,
    event_type, impact_level, product_names, concepts,
    reading_time, is_breaking
FROM news
WHERE category IN ({placeholders})
ORDER BY datetime(published_at) DESC
LIMIT ? OFFSET ?
"""
        c.execute(query, cats + [page_size, offset])
    else:
        c.execute("""
SELECT
    id, url, title_cn, summary_cn, source, category, region,
    published_at, image_url,
    event_type, impact_level, product_names, concepts,
    reading_time, is_breaking
FROM news
ORDER BY datetime(published_at) DESC
LIMIT ? OFFSET ?
""", (page_size, offset))

    rows = c.fetchall()
    conn.close()

    return rows

def get_categories():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
SELECT
    category,
    COUNT(*) as count
FROM news
WHERE category IS NOT NULL AND category != ''
GROUP BY category
ORDER BY count DESC
""")

    rows = c.fetchall()
    conn.close()

    return [{"category": r["category"], "count": r["count"]} for r in rows]


def get_hot_topics(limit=10):
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
SELECT
    id, category, keywords, title_cn, source, published_at,
    impact_level, is_breaking
FROM news
WHERE keywords IS NOT NULL AND keywords != ''
  AND date(published_at) = date('now')
ORDER BY datetime(published_at) DESC
""")

    rows = c.fetchall()
    conn.close()

    keyword_map = {}

    for r in rows:
        tags = [k.strip() for k in r["keywords"].split("，") if k.strip()]
        tags = [k for k in tags if k not in ("", "、")]

        for tag in tags:
            if tag not in keyword_map:
                keyword_map[tag] = {
                    "topic": tag,
                    "count": 0,
                    "articles": []
                }
            keyword_map[tag]["count"] += 1
            keyword_map[tag]["articles"].append({
                "id": r["id"],
                "title_cn": r["title_cn"],
                "source": r["source"],
                "category": r["category"],
                "published_at": r["published_at"],
                "impact_level": r["impact_level"],
                "is_breaking": r["is_breaking"]
            })

    topics = sorted(keyword_map.values(), key=lambda x: x["count"], reverse=True)

    return topics[:limit]


def news_exists(url):

    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "SELECT 1 FROM news WHERE url=? LIMIT 1",
        (url,)
    )

    result = c.fetchone()

    conn.close()

    return result is not None