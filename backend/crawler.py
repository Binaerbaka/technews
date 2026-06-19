import feedparser
import requests
import trafilatura
from db import insert_news
from ai import process_v3, is_tech_news
from db import news_exists
from filters import is_sensitive
from content_filter import review as content_review

RSS_URL = "https://feeds.arstechnica.com/arstechnica/index"

RSS_SOURCES = [
    {
        "name": "Ars Technica",
        "url": "https://feeds.arstechnica.com/arstechnica/index",
        "category": "Technology"
    },
    {
        "name": "TechCrunch",
        "url": "https://techcrunch.com/feed/",
        "category": "Startup"
    },
    {
        "name": "The Verge",
        "url": "https://www.theverge.com/rss/index.xml",
        "category": "Technology"
    },
    {
        "name": "Wired",
        "url": "https://www.wired.com/feed/rss",
        "category": "Technology"
    }
]


def process_article(entry, content, source_name, category_name, verdict=None):

     # 1️⃣ 先包装成 ai.py 需要的结构
    article = {
        "url": entry.link,
        "title_en": entry.title,
        "content_en": content,
        "author": "",
        "source": source_name,
        "category": category_name,
        "published_at": entry.get("published", ""),
        "image_url": ""
    }

    # 2️⃣ 调用 AI处理（关键）
    article = process_v3(article)

    # 2.5️⃣ 附加审查结果
    if verdict:
        article["sensitive_score"] = verdict.score
        article["sensitive_reason"] = verdict.reason

    print(article["title_cn"])
    print(article["summary_cn"])
    print("分类:", article["category"])
    print("事件:", article["event_type"])
    print("影响力:", article["impact_level"])

    # 3️⃣ 写入数据库
    insert_news(article)
    return article

def fetch_article_content(url: str) -> str:
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return ""

        content = trafilatura.extract(downloaded)

        return content or ""

    except Exception as e:
        print("正文抓取失败:", e)
        return ""


def fetch_news():
    result = []

    for source in RSS_SOURCES:
        print(f"开始抓取: {source['name']}")
        feed = feedparser.parse(source["url"])
        count = 0

        for entry in feed.entries:  
            if count >= 5:  # 每个源只抓前5条，避免过多重复
                break

            try:

                if news_exists(entry.link):
                    print(
                        f"新闻已存在，跳过: {entry.link}"
                    )
                    continue 
                
                print(
                    f"发现新文章: {entry.title}"
                )       

                content = fetch_article_content(entry.link)


                if not content:
                    continue

                # 三级内容审查
                verdict = content_review(entry.title, content)
                if verdict.decision == "block":
                    print(f"[审查 BLOCK ] {entry.title[:50]}")
                    print(f"  原因: {verdict.reason}")
                    continue

                if not is_tech_news(entry.title, content):
                    print(f"AI判定非科技-跳过: {entry.title}")
                    continue

                # 标记敏感分数（flag 决策）
                if verdict.decision == "flag":
                    print(f"[审查 FLA⅁] {entry.title[:50]} (score={verdict.score})")

                # 🌟 1. 接收 process_article 返回的值
                processed_article = process_article(
                    entry,
                    content,
                    source["name"],
                    source["category"],
                    verdict=verdict
                )

                # 🌟 2. 将处理好的文章添加到结果列表中（注意缩进，必须在循环内）
                if processed_article:
                    result.append(processed_article)

                count += 1

            except Exception as e:
                print("抓取失败:", e)
    
    # 这里不需要再 append 了，直接返回存好数据的 result
    return result   # ⭐⭐⭐ 必须加这个
