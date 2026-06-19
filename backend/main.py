from db import get_news, get_conn, get_categories, get_hot_topics


# =========================
# 新闻列表逻辑
# =========================
def get_news_list(page=1, page_size=10, category=None):

    rows = get_news(page, page_size, category)

    return {
        "page": page,
        "page_size": page_size,
        "data": [
            {
                "id": r["id"],
                "url": r["url"],

                "title_cn": r["title_cn"] or r["title_en"],
                "summary_cn": r["summary_cn"] or "",

                "source": r["source"],
                "category": r["category"],
                "region": r["region"] or "",

                "event_type": r["event_type"] or "",
                "impact_level": r["impact_level"],
                "product_names": r["product_names"] or "",
                "concepts": r["concepts"] or "",
                "reading_time": r["reading_time"] or 0,
                "is_breaking": r["is_breaking"] or 0,

                "published_at": r["published_at"],

                "image_url": r["image_url"] or ""
            }
            for r in rows
        ]
    }


# =========================
# 分类列表逻辑
# =========================
def get_category_list():
    return get_categories()


# =========================
# 当日热点逻辑
# =========================
def get_hot_list(limit=10):
    return get_hot_topics(limit)


# =========================
# 新闻详情逻辑
# =========================
def get_news_detail(news_id: int):

    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT * FROM news WHERE id=?", (news_id,))
    r = c.fetchone()
    conn.close()

    if not r:
        return {"error": "not found"}

    return {
        "id": r["id"],
        "url": r["url"],

        "title_en": r["title_en"],
        "content_en": r["content_en"],

        "author": r["author"],
        "source": r["source"],
        "category": r["category"],
        "published_at": r["published_at"],

        "title_cn": r["title_cn"] or r["title_en"],
        "content_cn": r["content_cn"] or r["content_en"],

        "summary_cn": r["summary_cn"] or "",
        "ai_analysis": r["ai_analysis"] or "",

        "event_type": r["event_type"] or "",
        "impact_level": r["impact_level"],
        "product_names": r["product_names"] or "",
        "sentiment": r["sentiment"] or "",
        "concepts": r["concepts"] or "",
        "companies": r["companies"] or "",
        "quality_score": r["quality_score"],
        "difficulty": r["difficulty"] or "",
        "region": r["region"] or "",

        "keywords": r["keywords"] or "",
        "reading_time": r["reading_time"] or 0,
        "is_breaking": r["is_breaking"] or 0,
        "is_top": r["is_top"] or 0
    }