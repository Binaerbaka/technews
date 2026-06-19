from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import main
import scheduler
from db import get_conn   # ⭐ 你少了这个

app = FastAPI()

# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# 启动定时任务
# =========================
# @app.on_event("startup")
# def startup():
#     scheduler.start()

# =========================
# 根路径（避免404）
# =========================
@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "News API running",
        "docs": "/docs",
        "news": "/news",
        "categories": "/categories",
        "hot": "/hot"
    }

# =========================
# 新闻列表
# =========================
@app.get("/news")
def news(page: int = 1, page_size: int = 999, category: str = None):
    return main.get_news_list(page, page_size, category)

# =========================
# 分类列表（含文章计数）
# =========================
@app.get("/categories")
def categories():
    return main.get_category_list()

# =========================
# 当日热点（按关键词聚合）
# =========================
@app.get("/hot")
def hot(limit: int = 10):
    return main.get_hot_list(limit)

# =========================
# 新闻详情
# =========================
@app.get("/news/{news_id}")
def news_detail(news_id: int):
    return main.get_news_detail(news_id)

# =========================
# ⭐ 调试数据库（你现在非常需要）
# =========================
@app.get("/debug")
def debug():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        SELECT id, title_cn, source, published_at
        FROM news
        ORDER BY id DESC
        LIMIT 20
    """)

    rows = c.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "title": r[1],
            "source": r[2],
            "time": r[3]
        }
        for r in rows
    ]

# =========================
# 数据库数量
# =========================
@app.get("/count")
def count():
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM news")
    total = c.fetchone()[0]

    conn.close()

    return {"total": total}