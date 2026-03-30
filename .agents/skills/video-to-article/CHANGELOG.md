# Changelog

## [3.1.0] - 2026-03-30

### 新增：文章转小红书卡片图

**新增功能：**
- 新增 `article_to_images.py` 脚本，将 Markdown 文章按章节拆分为小红书风格卡片图
- 自动按 `##` 章节拆分为：封面卡、观点卡、内容卡、金句卡、概念卡、尾部卡
- HTML/CSS 渲染 + Playwright 截图输出 1080x1440 PNG 图片
- 支持 `--dry-run` 预览拆分方案、自定义尺寸、指定输出目录

**新增触发词：**
- "把这篇文章转成图片" / "文章转图片" / "生成小红书卡片"

**新增依赖：**
- `playwright`（可选，`pip install playwright && playwright install chromium`）

---

## [3.0.0] - 2026-03-30

### 重大更新：整合 article-polisher skill 为单一 skill

**架构变更：**
- 将 article-polisher skill 整合进 video-to-article，形成完整闭环
- 删除 `.rewrite_pending` 标记文件机制，改为脚本输出 `NEEDS_AI_POLISH` 标记
- Claude Code 读到标记后直接执行 AI 润色，无需额外 skill 或中间文件

**删除的文件：**
- `.agents/skills/article-polisher/` (整个目录)
- `scripts/auto_article.sh` (不再需要包装脚本)
- `scripts/generate_article_whisper.py` (已在 v2.4.0 删除)
- `scripts/auto_rewrite_article.py`、`rewrite_article.py`、`rewrite_and_clean.py` (已在 v2.4.0 删除)
- `templates/article-template.md` (已在 v2.4.0 删除)

**新增功能：**
- AI 润色 prompt 模板直接嵌入 SKILL.md workflow
- 支持两种使用场景：视频转文章（完整流程）+ 仅润色已有文章
- 合并两个 skill 的触发词

---

## [2.4.0] - 2026-03-30

### 明确两阶段处理架构

- 区分"自动排版"（脚本规则处理）和"AI润色"（Claude Code 执行）
- `polish_transcript_auto()` → `organize_transcript()`
- `--no-polish` → `--no-format`
- 修复 SKILL.md 文档错误
- 删除冗余脚本

---

## [2.3.0] - 2026-03-23

### 自动 AI 重写

- 检测缺少标点的转录文本后自动标记
- Claude Code 执行 AI 润色

---

## [2.2.0] - 2026-03-23

### 自动排版默认启用

---

## [2.1.0] - 2026-03-23

### 新增润色参数

---

## [2.0.0] - 2026-03-23

### 智能双模式转录

- Whisper AI 集成
- 有字幕用字幕，无字幕自动切换

---

## [1.0.0] - 2026-03-23

### 初始版本

- yt-dlp 字幕提取
- VTT 解析
- 智能分类
- 结构化文章模板
