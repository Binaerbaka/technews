from crawler import fetch_news

articles = fetch_news()

print("\n====================")
print("最终数量:", len(articles))
print("====================\n")

for i, a in enumerate(articles):
    print(f"第{i+1}篇")
    print("标题:", a.get("title_en"))
    print("长度:", len(a.get("content_en", "")))
    print("链接:", a.get("url"))
    print("--------------------")