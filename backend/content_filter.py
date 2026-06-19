"""
Content Filter — 独立三级审查引擎
==================================

架构：
  关键词粗筛 → LLM 语义判决 → 分流决策

分流规则：
  一级 (extreme)    — 暴力/恐怖 → 直接 BLOCK，不走 LLM
  二级 (war)        — 战争/军事  → 逐条 LLM 语义验证
  三级 (political)  — 政治/政客  → LLM 判断核心主题

输出：
  Verdict(decision, score, reason, category)
   ─ decision: "block" | "flag" | "allow"
   ─ score:    0.0 ~ 1.0  越高越敏感
   ─ reason:   匹配到的关键词 / AI 判断依据
   ─ category: 文章语义类别
"""

from dataclasses import dataclass, field
from ai import semantic_classify


# ============================================================
# 一级：极端内容 — 命中即 BLOCK，不调用 LLM
# ============================================================
EXTREME_KEYWORDS = [
    "terroris", "isis", "taliban",
    "massacre", "genocide", "torture",
    "assassination", "mass shooting",
    "hostage", "kidnapping",
    "riot", "coup d", "insurgent", "militant",
    "hezbollah", "houthi", "al-qaeda",
    "regime change", "regime overthrew",
    "屠杀", "酷刑", "人质", "绑架",
    "暗杀", "政变", "暴乱",
    "种族", "racist", "white supremac",
    "极端", "extremis",
]


# ============================================================
# 二级：军事战争 — 命中 → 调用 LLM 语义验证
# ============================================================
WAR_KEYWORDS = [
    "military", "army", "navy", "air force",
    "defense department", "pentagon",
    "weapon", "missile", "drone strike", "drone attack",
    "troops", "soldier", "infantry", "artillery",
    "airstrike", "tank", "bomber", "fighter jet",
    "warship", "submarine", "nuclear weapon",
    " war ", "invasion", "conflict", " battle",
    "offensive", "ceasefire", "frontline",
    "deploy", " combat", "bombing", "shelling",
    "casualty", "killed", "dead", "death toll",
    "nato", "north korea",
    "ukraine", "russia", "kremlin", "moscow", "kyiv",
    "gaza", "israel", "palestine", "hamas",
    "ukraine war", "russo-", "zelensky",
    "军事", "战争", "军队", "武器", "导弹", "入侵",
    "士兵", "阵亡", "死亡", "伤亡", "战役", "战场",
    "空袭", "轰炸", "炮击", "交战", "前线", "部署",
    "坦克", "战斗机", "军舰", "潜艇", "核武器",
    "北约", "征兵", "动员",
    "乌克兰", "俄罗斯", "克里姆林", "基辅",
    "以色列", "巴勒斯坦", "加沙",
]


# ============================================================
# 三级：政治 / 政策 — 命中 → LLM 判断核心主题
# ============================================================
POLITICAL_KEYWORDS = [
    "election", "president", "congress", "senate",
    "parliament", "governor", "minister",
    "democrat", "republican", "democrats", "republicans",
    "biden", "trump", "putin", "xi jinping",
    "political", "politician", "legislation",
    "bill passed", "executive order",
    "supreme court", "federal",
    "government shutdown", "government regulation",
    "tariff", "trade war", "sanctions", "embargo",
    "geopolitic", "diplomat", "treaty", "alliance",
    "china communist", "communist party",
    "south china sea",
    "protest", "crackdown", "censor", "surveillance",
    "border wall", "immigration policy",
    "政权", "执政", "在野", "反对党",
    "选举", "投票", "总统", "国会", "议会",
    "民主党", "共和党", "拜登", "特朗普",
    "政治", "政客", "立法", "法案", "行政令",
    "最高法院", "联邦政府",
    "关税", "贸易战", "制裁", "地缘", "外交",
    "抗议", "示威", "审查",
    "人权", "human rights", "维吾尔",
    "台湾", "taiwan", "tibet", "西藏",
    "香港", "hong kong",
    "间谍", "spy", "情报", "特务", "国安",
    "cia", "fsb", "intelligence agency",
    "独裁", "dictator", "authoritarian",
]


# ============================================================
# Tech 信号词 — 用于快速判断是否可能为科技新闻
# ============================================================
TECH_SIGNALS = [
    "ai ", "artificial intelligence", "machine learning",
    "chip", "processor", "gpu", "cpu", "semiconductor",
    "electric vehicle", "ev ", "battery", "autonomous",
    "rocket", "spacex", "nasa", "satellite", "space",
    "quantum", "blockchain", "crypto", "bitcoin",
    "smartphone", "iphone", "android",
    "cloud", "aws", "azure", "server", "data center",
    "open source", "github", "api", "sdk",
    "robot", "automation",
    "biotech", "gene", "crispr", "dna",
    "solar", "renewable", "fusion",
    "venture capital", "funding", "series a", "ipo",
    "antitrust", "ftc",
    "display", "oled", "vr ", "ar ", "metaverse",
    "streaming", "netflix", "youtube",
    "fintech", "payment",
    "合同", "contract", "采购", "acquisition",
    "芯片", "半导", "处理器", "显卡",
    "电动", "电池", "自动驾",
    "航天", "火箭", "卫星", "太空",
    "手机", "数码", "苹果", "华为",
    "开源", "开发", "编程", "代码",
    "融资", "风投", "投资", "上市",
    "安全", "漏洞", "攻击",
    "机器人", "云计算", "大模型",
    "云", "saas", "paas", "iaas",
]


@dataclass
class Verdict:
    decision: str          # "block" | "flag" | "allow"
    score: float           # 0.0 ~ 1.0
    tier: str              # "extreme" | "war" | "political" | "clean"
    matched: list = field(default_factory=list)
    ai_category: str = ""
    reason: str = ""


# ============================================================
# 核心函数：审查一篇文章
# ============================================================
def review(title: str, content: str) -> Verdict:
    """
    对一篇文章执行三级审查，返回 Verdict。
    调用方根据 decision 决定：block=丢弃, flag=标记入库, allow=正常入库。
    """
    text = (title + " " + content).lower()

    # ── 第一关：极端关键词 ──
    extreme_hits = [kw for kw in EXTREME_KEYWORDS if kw in text]
    if extreme_hits:
        return Verdict(
            decision="block",
            score=1.0,
            tier="extreme",
            matched=extreme_hits,
            reason=f"命中极端关键词: {', '.join(extreme_hits)}"
        )

    # ── 第二关：军事/战争关键词 ──
    war_hits = [kw for kw in WAR_KEYWORDS if kw in text]
    if war_hits:
        has_tech = _check_tech(text)
        if not has_tech:
            # 没有任何科技信号 → 直接 block，不浪费 LLM 调用
            return Verdict(
                decision="block",
                score=0.9,
                tier="war",
                matched=war_hits,
                reason=f"军事关键词无科技语境: {', '.join(war_hits)}"
            )
        # 有科技信号 → 让 LLM 做语义判决
        ai_cat = semantic_classify(title, content)
        if ai_cat in ("military_conflict", "extreme"):
            return Verdict(
                decision="block",
                score=0.85,
                tier="war",
                matched=war_hits,
                ai_category=ai_cat,
                reason=f"军事关键词 + AI判定={ai_cat}"
            )
        # 确认为科技内容（如 "乌克兰用 Starlink 维持互联网"）
        return Verdict(
            decision="flag",
            score=0.5,
            tier="war",
            matched=war_hits,
            ai_category=ai_cat,
            reason=f"军事语境但核心为科技, AI判定={ai_cat}"
        )

    # ── 第三关：政治/政策关键词 ──
    political_hits = [kw for kw in POLITICAL_KEYWORDS if kw in text]
    if political_hits:
        has_tech = _check_tech(text)
        if not has_tech:
            # 纯政治，无科技语境 → block
            return Verdict(
                decision="block",
                score=0.75,
                tier="political",
                matched=political_hits,
                reason=f"政治关键词无科技语境: {', '.join(political_hits)}"
            )
        # 有科技信号 → LLM 深度语义判断
        ai_cat = semantic_classify(title, content)
        if ai_cat in ("tech_business", "tech_policy"):
            # 核心是科技/商业（如 "特朗普签署芯片关税行政令"）
            return Verdict(
                decision="flag",
                score=0.3,
                tier="political",
                matched=political_hits,
                ai_category=ai_cat,
                reason=f"政治语境但核心为科技, AI判定={ai_cat}"
            )
        elif ai_cat == "politics":
            return Verdict(
                decision="block",
                score=0.7,
                tier="political",
                matched=political_hits,
                ai_category=ai_cat,
                reason=f"政治关键词 + AI判定=纯政治"
            )
        else:
            return Verdict(
                decision="block",
                score=0.8,
                tier="political",
                matched=political_hits,
                ai_category=ai_cat,
                reason=f"政治关键词 + AI判定={ai_cat}"
            )

    # ── 通过全部审查 ──
    return Verdict(
        decision="allow",
        score=0.0,
        tier="clean",
        reason="未命中任何敏感关键词"
    )


# ============================================================
# 工具函数
# ============================================================
def _check_tech(text: str) -> bool:
    for kw in TECH_SIGNALS:
        if kw in text:
            return True
    return False


def check_keywords_only(title: str, content: str) -> Verdict:
    """
    仅关键词检查（不调 LLM），用于快速预筛。
    """
    text = (title + " " + content).lower()

    ext = [kw for kw in EXTREME_KEYWORDS if kw in text]
    if ext:
        return Verdict(decision="block", score=1.0, tier="extreme", matched=ext)

    war = [kw for kw in WAR_KEYWORDS if kw in text]
    if war:
        return Verdict(decision="block", score=0.9, tier="war", matched=war)

    pol = [kw for kw in POLITICAL_KEYWORDS if kw in text]
    if pol:
        return Verdict(decision="flag", score=0.5, tier="political", matched=pol)

    return Verdict(decision="allow", score=0.0, tier="clean")
