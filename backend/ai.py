from openai import OpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL


client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL
)


def is_tech_news(title, content):
    prompt = f"""
标题：
{title}

正文摘要（前500字）：
{content[:500]}

请判断以上内容是否为科技新闻。

注意：
- 科技新闻：关于AI、芯片、电动汽车、航天、软件、硬件、互联网、创业融资、科技公司、科学发现等
- 非科技新闻：关于政治选举、军事冲突、地缘争端、战争、外交、人权、社会运动等

要求：如果属于科技新闻返回 1，否则返回 0。只返回数字，不要其他文字。
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是内容分类助手，只返回 1 或 0"},
                {"role": "user", "content": prompt}
            ]
        )
        result = response.choices[0].message.content.strip()
        return result == "1"
    except:
        return False


def ask(prompt):
    res = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    return res.choices[0].message.content
    

def translate(content):

    print("正在翻译...")

    prompt = f"""
将下面科技新闻正文翻译成简体中文。

要求：
1. 保留技术术语
2. 保留公司名称
3. 保留产品名称
4. 使用自然中文
5. 不要总结
6. 不要删减

正文：
{content}
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是专业科技翻译器"},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content.strip()


def summarize(title, content):

    print("正在总结...")

    prompt = f"""
标题：
{title}

正文：
{content}

请生成科技新闻摘要。

要求：
1. 中文输出
2. 80字以内
3. 提取核心事件
4. 不要评论

输出格式：
摘要：
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是科技新闻摘要助手"},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content.strip()


def analyze(title, content):

    print("正在分析...")

    prompt = f"""
标题：
{title}

正文：
{content}
请分析这条科技新闻。
要求：
1. 分析新闻背后的技术趋势
2. 分析相关公司可能的战略意图
3. 分析对行业的潜在影响
但不要用任何记号分段输出，直接输出分析内容，不超过300个字。
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是科技行业分析专家"},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content.strip()


def categorize(title, content):

    print("正在分类...")

    prompt = f"""
标题：
{title}

正文：
{content}

请判断这条科技新闻属于下面哪个分类。

可选分类：
人工智能, 芯片半导体, 电动汽车, 航天太空, 社交媒体, 网络安全, 手机数码, 云计算, 创业融资, 政策监管, Web3加密, 生物科技, 绿色科技, 金融科技, 农业科技, 先进制造, 量子计算, 能源工程, 开发工具/开源, 其他科技

要求：
1. 只返回一个最匹配的分类名称
2. 不要返回任何其他文字

输出格式：
人工智能
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是科技新闻分类助手，只返回分类名称"},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content.strip()


def extract_keywords(title, content):

    print("正在提取关键词...")

    prompt = f"""
标题：
{title}

正文：
{content}

请提取这条科技新闻的核心关键词。

要求：
1. 返回3个以内的关键词或短语
2. 优先提取公司名、产品名、技术名、事件名
3. 用中文逗号分隔
4. 不要返回任何其他文字

输出格式：
苹果, Vision Pro, 空间计算
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是关键词提取助手，只返回逗号分隔的关键词"},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content.strip()


def process(article):
    print("正在处理:", article["title_en"])

    title_cn = translate(article["title_en"])
    content_cn = translate(article["content_en"])
    summary_cn = summarize(
        article["title_en"],
        article["content_en"]
    )

    analysis_cn = analyze(
        article["title_en"],
        article["content_en"]
    )
    return {
        **article,
        "title_cn": title_cn,
        "content_cn": content_cn,
        "summary_cn": summary_cn,
        "ai_analysis": analysis_cn
    }


def classify_event_type(title, content):
    print("正在判断事件类型...")
    prompt = f"""
标题：
{title}

正文：
{content}

请判断这条科技新闻属于哪种事件类型。

可选类型：
产品发布, 重磅更新, 融资收购, 财报发布, 高管变动, 行业峰会, 政策监管, 漏洞攻击, 学术论文

要求：
1. 只返回一个最匹配的类型名称
2. 不要返回任何其他文字
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是科技事件分类助手，只返回事件类型名称"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def rate_impact(title, content):
    print("正在评估影响力...")
    prompt = f"""
标题：
{title}

正文：
{content}

请评估这条科技新闻对行业的影响力等级。

1 = 微小变动（日常小功能迭代、常规版本更新）
2 = 行业关注（值得行业人士留意的进展）
3 = 里程碑/巨震（足以改变赛道格局的重大事件）

要求：只返回数字 1、2 或 3，不要其他文字。
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是科技行业分析师，评估新闻影响力，只返回数字"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def extract_product_names(title, content):
    print("正在提取产品名...")
    prompt = f"""
标题：
{title}

正文：
{content}

请提取文中提及的特定软硬件产品、开源项目或学术论文名称。

要求：
1. 返回 3 个以内的名称
2. 用中文逗号分隔
3. 优先提取：ChatGPT、Vision Pro、iPhone、Sora 这类具体产品/模型名
4. 不要返回公司名，只返回产品/项目/论文名
5. 不要返回任何其他文字

输出格式：
ChatGPT-5, Vision Pro, Llama 4
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是产品名称提取助手，只返回逗号分隔的产品/项目/论文名"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def analyze_sentiment(title, content):
    print("正在分析情感...")
    prompt = f"""
标题：
{title}

正文：
{content}

请判断这条科技新闻传达的情感倾向。

要求：只返回以下之一：正面、中性、负面
不要返回任何其他文字。
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是情感分析助手，只返回正面/中性/负面"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def extract_concepts(title, content):
    print("正在提取科技概念...")
    prompt = f"""
标题：
{title}

正文：
{content}

请提取文中提及的技术栈或前沿科技概念。

范围包括但不限于：
- 硬技术栈：React, Kubernetes, GPT-4, PyTorch
- 前沿概念：提示词工程, 具身智能, 数字孪生, Agent, RAG

要求：
1. 返回 5 个以内的概念或技术栈名称
2. 用中文逗号分隔，英文技术栈保留原名
3. 不要返回公司名或产品名
4. 不要返回任何其他文字

输出格式：
提示词工程, Kubernetes, 数字孪生
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是技术概念提取助手，只返回逗号分隔的技术栈/概念名"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def extract_companies(title, content):
    print("正在提取公司名...")
    prompt = f"""
标题：
{title}

正文：
{content}

请提取文中提及的公司或组织名称。

要求：
1. 返回 5 个以内的公司/组织名
2. 用中文逗号分隔
3. 只返回公司/组织名，不返回产品名、人名
4. 不要返回任何其他文字

输出格式：
OpenAI, 微软, 特斯拉
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是公司名提取助手，只返回逗号分隔的公司/组织名"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def rate_quality(title, content):
    print("正在评估文章质量...")
    prompt = f"""
标题：
{title}

正文：
{content}

请评估这篇科技新闻的文章质量。

评分标准：
- 1-3：标题党、水文、广告软文
- 4-6：常规新闻报道，信息量一般
- 7-8：深度分析，有独到见解
- 9-10：独家爆料，极具价值的深度报道

要求：只返回 1.0 到 10.0 之间的数字，不要其他文字。
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是文章质量评估助手，只返回 1.0-10.0 的数字"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def classify_difficulty(title, content):
    print("正在判断阅读难度...")
    prompt = f"""
标题：
{title}

正文：
{content}

请判断这篇科技新闻的阅读难度。

分级标准：
- 入门：面向大众读者，不需要专业知识
- 进阶：面向行业从业者，涉及一定专业概念
- 专家：面向研究人员，包含大量技术细节和术语

要求：只返回以下之一：入门、进阶、专家
不要返回任何其他文字。
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是阅读难度评估助手，只返回 入门/进阶/专家"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def classify_region(title, content):
    print("正在判断地域...")
    prompt = f"""
标题：
{title}

正文：
{content}

请判断这条科技新闻的主要地域指向。

可选地域：硅谷, 国内, 欧洲, 亚洲, 全球

要求：只返回一个地域名称，不要其他文字。
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是地域分类助手，只返回地域名称"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def semantic_classify(title, content):
    """判断文章核心主题类别（供 content_filter 调用）"""
    print("正在语义分类...")
    prompt = f"""
标题：
{title}

正文（前 600 字）：
{content[:600]}

请判断这篇文章的核心主题属于以下哪一类。

类别说明：
- tech_business  : 科技产品发布、企业技术合作、云服务采购、芯片量产、软件更新、融资上市、专利授权
- tech_policy    : 科技产业政策、半导体关税、数据隐私立法、反垄断调查、出口管制（核心仍是科技产业）
- politics       : 纯政治事件、选举、政府人事、党派斗争、外交访问（不涉及科技产业）
- military_conflict : 战争进展、军事行动、武器部署、战场伤亡
- extreme        : 暴力恐怖袭击、屠杀、极端主义

判断原则：
**这篇文章真正在讲什么？**
如果去掉标题中的人名/地名，内容核心仍然是技术或商业 → tech_business 或 tech_policy
如果去掉技术名词后，核心是政治事件或战争 → politics 或 military_conflict

要求：只返回一个类别名称，不要其他文字。
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是内容语义分类助手，只返回类别名称"},
                {"role": "user", "content": prompt}
            ]
        )
        result = response.choices[0].message.content.strip()
        valid = {"tech_business", "tech_policy", "politics", "military_conflict", "extreme"}
        if result in valid:
            return result
        return "politics"
    except Exception as e:
        print(f"语义分类失败: {e}")
        return "politics"


def process_v3(article):
    print("正在处理:", article["title_en"])

    title_cn = translate(article["title_en"])
    content_cn = translate(article["content_en"])
    summary_cn = summarize(article["title_en"], article["content_en"])
    analysis_cn = analyze(article["title_en"], article["content_en"])
    category = categorize(article["title_en"], article["content_en"])
    keywords = extract_keywords(article["title_en"], article["content_en"])

    event_type = classify_event_type(article["title_en"], article["content_en"])
    impact_level = rate_impact(article["title_en"], article["content_en"])
    product_names = extract_product_names(article["title_en"], article["content_en"])
    sentiment = analyze_sentiment(article["title_en"], article["content_en"])
    concepts = extract_concepts(article["title_en"], article["content_en"])
    companies = extract_companies(article["title_en"], article["content_en"])
    quality_score = rate_quality(article["title_en"], article["content_en"])
    difficulty = classify_difficulty(article["title_en"], article["content_en"])
    region = classify_region(article["title_en"], article["content_en"])

    reading_time = max(1, len(content_cn) // 200)
    word_count = len(content_cn)

    import hashlib
    content_hash = hashlib.md5(
        article["content_en"].encode("utf-8")
    ).hexdigest()

    return {
        **article,
        "title_cn": title_cn,
        "content_cn": content_cn,
        "summary_cn": summary_cn,
        "ai_analysis": analysis_cn,
        "category": category,
        "keywords": keywords,
        "event_type": event_type,
        "impact_level": int(impact_level) if impact_level.isdigit() else 0,
        "product_names": product_names,
        "sentiment": sentiment,
        "concepts": concepts,
        "companies": companies,
        "quality_score": float(quality_score) if quality_score.replace('.','').isdigit() else 0.0,
        "difficulty": difficulty,
        "region": region,
        "reading_time": reading_time,
        "word_count": word_count,
        "content_hash": content_hash,
        "is_translated": 1,
        "original_lang": "en",
    }