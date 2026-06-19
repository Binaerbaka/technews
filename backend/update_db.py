import hashlib
import time
from db import get_conn
from ai import (
    translate, summarize, analyze, categorize, extract_keywords,
    classify_event_type, rate_impact, extract_product_names,
    analyze_sentiment, extract_concepts, extract_companies,
    rate_quality, classify_difficulty, classify_region,
    is_tech_news
)
from content_filter import review as content_review


WEAK_CATEGORIES = {"其他科技", "General", "Technology", "Startup", "", None}


# ============================================================
# 第零步：二次过滤 — 检查已入库的敏感/非科技新闻
# ============================================================
def filter_sensitive(dry_run=True):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT id, title_en, title_cn, content_en, source, category FROM news")
    rows = c.fetchall()
    flagged = []

    print(f"正在扫描 {len(rows)} 条新闻，进行三级内容审查...\n")

    for r in rows:
        rid = r["id"]
        title = (r["title_en"] or "") + " " + (r["title_cn"] or "")
        content = r["content_en"] or ""

        verdict = content_review(r["title_en"] or "", content)

        if verdict.decision == "block":
            tag = "BLOCK"
            flagged.append(rid)
        elif verdict.decision == "flag":
            tag = "FLA⅁"
        else:
            continue

        print(f"  [{tag}] ID={rid} | 来源={r['source']} | tier={verdict.tier} | score={verdict.score}")
        print(f"    标题: {(r['title_cn'] or r['title_en'])[:80]}")
        print(f"    原因: {verdict.reason}")
        if verdict.ai_category:
            print(f"    AI分类: {verdict.ai_category}")

    conn.close()

    print(f"\n{'='*60}")
    print(f"审查结果: {len(flagged)}/{len(rows)} 篇不通过 (BLOCK)")
    if flagged:
        print(f"BLOCK 的 ID: {flagged}")
    if dry_run:
        print("(仅检查模式，未执行删除)")
    print(f"{'='*60}\n")
    return flagged


# ============================================================
# 第零步·二：重新精准定位 — 弱分类文章回炉重分类
# ============================================================
def reclassify_uncertain():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        SELECT id, title_en, content_en, category, region
        FROM news
        WHERE category IN ('其他科技', 'General', 'Technology', 'Startup')
           OR category IS NULL
           OR category = ''
           OR region IS NULL
           OR region = ''
    """)
    rows = c.fetchall()

    if not rows:
        print("没有需要重新分类的新闻\n")
        conn.close()
        return 0

    print(f"找到 {len(rows)} 条分类不精准的新闻，正在重新定位...\n")

    for i, r in enumerate(rows):
        rid = r["id"]
        title = r["title_en"] or ""
        content = r["content_en"] or ""

        if not content:
            continue

        print(f"[{i+1}/{len(rows)}] ID={rid} | {title[:40]}")

        updates = {}

        need_cat = (r["category"] or "") in WEAK_CATEGORIES
        need_region = not r["region"]

        if need_cat:
            print("  → 重新分类")
            try:
                v = categorize(title, content)
                if v and v not in WEAK_CATEGORIES:
                    updates["category"] = v
                time.sleep(0.5)
            except Exception as e:
                print(f"  ✗ 分类失败: {e}")

        if need_region:
            print("  → 重新判断地域")
            try:
                v = classify_region(title, content)
                if v:
                    updates["region"] = v
                time.sleep(0.5)
            except Exception as e:
                print(f"  ✗ 地域判断失败: {e}")

        if updates:
            set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
            values = list(updates.values()) + [rid]
            c.execute(f"UPDATE news SET {set_clause} WHERE id = ?", values)
            conn.commit()
            print(f"  ✅ 已更新: {updates}")
        else:
            print("  ⏭️ 无需更新")

    conn.close()
    print(f"\n重新分类完成，共处理 {len(rows)} 条\n")
    return len(rows)


# ============================================================
# 第零步·三：缺失字段二次补全
# ============================================================
def compute_fields(content_en: str, content_cn: str) -> dict:
    reading_time = max(1, len(content_cn) // 200)
    word_count = len(content_cn)
    content_hash = hashlib.md5(content_en.encode("utf-8")).hexdigest()
    return {
        "reading_time": reading_time,
        "word_count": word_count,
        "content_hash": content_hash,
        "is_translated": 1,
        "original_lang": "en",
    }


def update_missing():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        SELECT * FROM news
        WHERE event_type IS NULL OR event_type = ''
           OR impact_level IS NULL
           OR product_names IS NULL OR product_names = ''
           OR sentiment IS NULL OR sentiment = ''
           OR concepts IS NULL OR concepts = ''
           OR companies IS NULL OR companies = ''
           OR quality_score IS NULL
           OR difficulty IS NULL OR difficulty = ''
           OR region IS NULL OR region = ''
           OR keywords IS NULL OR keywords = ''
           OR category IS NULL OR category = ''
           OR title_cn IS NULL OR title_cn = ''
           OR content_cn IS NULL OR content_cn = ''
           OR summary_cn IS NULL OR summary_cn = ''
           OR ai_analysis IS NULL OR ai_analysis = ''
           OR reading_time IS NULL
           OR word_count IS NULL
           OR content_hash IS NULL OR content_hash = ''
        ORDER BY id
    """)

    rows = c.fetchall()
    total = len(rows)

    if total == 0:
        print("没有需要补全的数据，数据库状态完好\n")
        conn.close()
        return 0

    print(f"找到 {total} 条需要补全字段的新闻\n")

    for i, row in enumerate(rows):
        rid = row["id"]
        title_en = row["title_en"] or ""
        content_en = row["content_en"] or ""

        if not content_en:
            print(f"[{i+1}/{total}] ID={rid}  缺少原文，跳过")
            continue

        print(f"[{i+1}/{total}] ID={rid}  {title_en[:50]}...")

        updates = {}

        def safe_call(fn, *args):
            try:
                return fn(*args)
            except Exception as e:
                print(f"  ✗ {fn.__name__} 失败: {e}")
                return None

        # --- 翻译 ---
        if not row["title_cn"]:
            print("  → 翻译标题")
            v = safe_call(translate, title_en)
            if v: updates["title_cn"] = v; time.sleep(0.5)

        if not row["content_cn"]:
            print("  → 翻译正文")
            v = safe_call(translate, content_en)
            if v: updates["content_cn"] = v; time.sleep(1)

        # --- AI 处理 ---
        if not row["summary_cn"]:
            print("  → 摘要")
            v = safe_call(summarize, title_en, content_en)
            if v: updates["summary_cn"] = v; time.sleep(0.5)

        if not row["ai_analysis"]:
            print("  → 分析")
            v = safe_call(analyze, title_en, content_en)
            if v: updates["ai_analysis"] = v; time.sleep(0.5)

        if not row["category"]:
            print("  → 分类")
            v = safe_call(categorize, title_en, content_en)
            if v: updates["category"] = v; time.sleep(0.5)

        if not row["keywords"]:
            print("  → 关键词")
            v = safe_call(extract_keywords, title_en, content_en)
            if v: updates["keywords"] = v; time.sleep(0.5)

        # --- v3.0 新字段 ---
        if not row["event_type"]:
            print("  → 事件类型")
            v = safe_call(classify_event_type, title_en, content_en)
            if v: updates["event_type"] = v; time.sleep(0.5)

        if row["impact_level"] is None:
            print("  → 影响力")
            v = safe_call(rate_impact, title_en, content_en)
            if v and v.isdigit():
                updates["impact_level"] = int(v)
            time.sleep(0.5)

        if not row["product_names"]:
            print("  → 产品名")
            v = safe_call(extract_product_names, title_en, content_en)
            if v: updates["product_names"] = v; time.sleep(0.5)

        if not row["sentiment"]:
            print("  → 情感倾向")
            v = safe_call(analyze_sentiment, title_en, content_en)
            if v: updates["sentiment"] = v; time.sleep(0.5)

        if not row["concepts"]:
            print("  → 科技概念")
            v = safe_call(extract_concepts, title_en, content_en)
            if v: updates["concepts"] = v; time.sleep(0.5)

        if not row["companies"]:
            print("  → 公司名")
            v = safe_call(extract_companies, title_en, content_en)
            if v: updates["companies"] = v; time.sleep(0.5)

        if row["quality_score"] is None:
            print("  → 文章质量")
            v = safe_call(rate_quality, title_en, content_en)
            if v:
                try:
                    updates["quality_score"] = float(v)
                except ValueError:
                    pass
            time.sleep(0.5)

        if not row["difficulty"]:
            print("  → 阅读难度")
            v = safe_call(classify_difficulty, title_en, content_en)
            if v: updates["difficulty"] = v; time.sleep(0.5)

        if not row["region"]:
            print("  → 地域")
            v = safe_call(classify_region, title_en, content_en)
            if v: updates["region"] = v; time.sleep(0.5)

        # --- 逻辑计算字段 ---
        content_cn = updates.get("content_cn") or row["content_cn"] or ""
        if (row["reading_time"] is None) or (row["word_count"] is None) or (not row["content_hash"]):
            comp = compute_fields(content_en, content_cn)
            if row["reading_time"] is None:
                updates["reading_time"] = comp["reading_time"]
            if row["word_count"] is None:
                updates["word_count"] = comp["word_count"]
            if not row["content_hash"]:
                updates["content_hash"] = comp["content_hash"]
            if row["is_translated"] is None:
                updates["is_translated"] = comp["is_translated"]
            if not row["original_lang"]:
                updates["original_lang"] = comp["original_lang"]
            print("  → 逻辑字段已计算")

        if updates:
            set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
            values = list(updates.values()) + [rid]
            c.execute(f"UPDATE news SET {set_clause} WHERE id = ?", values)
            conn.commit()
            print(f"  ✅ 已更新 {len(updates)} 个字段")
        else:
            print("  ⏭️ 无需更新")

    conn.close()
    print(f"\n全部完成！共处理 {total} 条\n")
    return total


# ============================================================
# 主流程：三步走
# ============================================================
if __name__ == "__main__":
    import sys
    dry_run = "--delete" not in sys.argv

    print("=" * 60)
    if dry_run:
        print("TechNews 内容审查（仅检查模式）")
        print("使用 --delete 参数执行实际删除")
    else:
        print("TechNews 内容审查 & 清理")
    print("=" * 60)

    print("\n>>> 第 1 步：敏感内容审查")
    flagged = filter_sensitive(dry_run=dry_run)

    if not dry_run and flagged:
        print(">>> 执行删除...")
        conn = get_conn()
        c = conn.cursor()
        placeholders = ",".join(["?"] * len(flagged))
        c.execute(f"DELETE FROM news WHERE id IN ({placeholders})", flagged)
        conn.commit()
        conn.close()
        print(f"已删除 {len(flagged)} 条\n")

    print(">>> 第 2 步：弱分类文章精准定位")
    reclassified = reclassify_uncertain()

    print(">>> 第 3 步：缺失字段补全")
    updated = update_missing()

    print("=" * 60)
    print(f"总结：BLOCK {len(flagged)} 条 | 重新分类 {reclassified} 条 | 补全字段 {updated} 条")
    print("=" * 60)
