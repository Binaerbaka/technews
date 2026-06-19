# 更新日志

## Beta 3.0 (2026-06-16)

**前端**
- 顶部 5 tab：头条 / 最新 / AI / 科技 / 商业
- 底部 4 tab：首页 / 搜索 / 收藏 / 我的（自定义 tabBar）
- 搜索页：20 大分类网格直选 + 来源/地域 chips
- 详情页：⭐ 收藏 / 取消收藏，本地存储
- 我的页：统计、缓存清理、连接状态

**后端**
- 排序修复：按 `published_at` 倒序
- 分类映射修正 + 多分类查询（`WHERE IN`）
- 敏感内容双道过滤：关键词 → AI 判定
- `update_db.py` 三步：过滤删除 → 重分类 → 补全字段
- `requirements.txt` 依赖修正

**文件**
- 新增：`utils/config.ts`、`custom-tab-bar/`、`pages/search/`、`pages/favorites/`、`pages/mine/`、`filters.py`
- 修改：`app.json`、`pages/index/`、`pages/detail/`、`db.py`、`main.py`、`ai.py`、`crawler.py`、`config.py`、`requirements.txt`
- 重写：`update_db.py`
