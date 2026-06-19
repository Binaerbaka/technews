BLOCK_KEYWORDS = [
    # ========== 军事 / 战争 ==========
    "military", "army", "navy", "air force", "defense department",
    "pentagon", "weapon", "missile", "drone strike", "drone attack",
    "troops", "soldier", "infantry", "artillery", "airstrike",
    "tank", "bomber", "fighter jet", "warship", "submarine",
    "war", "invasion", "conflict", "battle", "offensive",
    "ceasefire", "casualty", "killed", "dead", "death toll",
    "bombing", "shelling", "combat", "frontline", "deploy",
    "isis", "taliban", "terroris", "insurgent", "militant",
    "nato", "north korea", "hezbollah", "houthi",
    "军事", "战争", "军队", "武器", "导弹", "入侵",
    "士兵", "阵亡", "死亡", "伤亡", "战役", "战场",
    "空袭", "轰炸", "炮击", "交战", "前线", "部署",
    "坦克", "战斗机", "军舰", "潜艇", "核武器",
    "北约", "征兵", "动员",

    # ========== 政治 / 选举 ==========
    "election", "president", "congress", "senate", "parliament",
    "democrat", "republican", "republicans", "democrats",
    "biden", "trump", "putin", "xi jinping",
    "political", "politician", "legislation", "bill passed",
    "supreme court", "federal", "government shutdown",
    "执政", "在野", "选举", "投票", "总统", "国会", "议会",
    "民主党", "共和党", "拜登", "特朗普",
    "政治", "政客", "立法", "法案",
    "最高法院", "联邦政府",

    # ========== 地缘 / 制裁 ==========
    "tariff", "trade war", "sanctions", "embargo",
    "geopolitic", "diplomat", "treaty", "alliance",
    "ukraine", "russia", "kremlin", "moscow", "kyiv",
    "gaza", "israel", "palestine", "hamas",
    "china communist", "communist party",
    "south china sea", "diaoyu", "senkaku",
    "抗议", "示威", "镇压", "审查",
    "关税", "贸易战", "制裁", "地缘", "外交", "条约",
    "乌克兰", "俄罗斯", "克里姆林", "莫斯科", "基辅",
    "以色列", "巴勒斯坦", "加沙",
    "南海", "钓鱼岛",
    "独裁", "dictator", "authoritarian",

    # ========== 人权 / 间谍 ==========
    "人权", "human rights", "维吾尔", "xinjiang",
    "台湾", "taiwan", "tibet", "西藏", "香港", "hong kong",
    "间谍", "情报", "特务", "国安", "国家安全",
    "间谍", "spy", "intelligence agency", "cia", "fsb",
    "边境", "border wall", "immigration",
    "crackdown", "censor", "surveillance state",
    "protest", "示威",

    # ========== 冲突 / 暴力 ==========
    "shooting", "massacre", "genocide", "torture",
    "hostage", "kidnapping", "assassination",
    "riot", "coup", "regime change",
    "枪击", "屠杀", "酷刑", "人质", "暗杀",
    "暴乱", "政变",
]


TECH_KEYWORDS = [
    "ai ", "artificial intelligence", "machine learning",
    "software", "hardware", "app", "startup", "ipo",
    "chip", "processor", "gpu", "cpu", "semiconductor",
    "electric vehicle", "ev ", "battery", "autonomous",
    "rocket", "spacex", "nasa", "satellite", "space",
    "quantum", "blockchain", "crypto", "bitcoin",
    "smartphone", "iphone", "android", "pixel",
    "cloud", "aws", "azure", "server", "data center",
    "open source", "github", "api", "sdk",
    "robot", "automation",
    "biotech", "gene", "crispr", "dna",
    "solar", "renewable", "fusion", "nuclear",
    "social media", "facebook", "twitter", "tiktok",
    "cyber", "hack", "ransomware", "malware",
    "venture capital", "funding", "series a", "seed round",
    "regulation", "antitrust", "ftc", "eu ",
    "display", "oled", "vr ", "ar ", "metaverse",
    "streaming", "netflix", "youtube", "spotify",
    "fintech", "payment", "banking",
    "人工", "智能", "算法", "模型", "大模型",
    "芯片", "半导", "处理器", "显卡",
    "电动", "电池", "自动驾",
    "航天", "火箭", "卫星", "太空",
    "手机", "数码", "苹果", "华为",
    "开源", "开发", "编程", "代码",
    "融资", "风投", "投资", "上市",
    "安全", "漏洞", "黑客", "攻击",
    "机器人", "自动",
    "游戏", "显卡", "gpu",
]


def is_blocked(title: str, content: str) -> bool:
    """含军事/政治关键词一律拦截，不设科技豁免"""
    text = (title + " " + content).lower()
    for kw in BLOCK_KEYWORDS:
        if kw in text:
            return True
    return False


def has_tech_signal(title: str, content: str) -> bool:
    text = (title + " " + content).lower()
    for kw in TECH_KEYWORDS:
        if kw in text:
            return True
    return False


# 保留旧函数名以兼容
def is_sensitive(title: str, content: str) -> bool:
    return is_blocked(title, content)
