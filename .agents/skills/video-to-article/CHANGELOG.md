# Changelog

## [4.3.0] - 2026-04-01

### 新增 AI 观点分析功能

- 每篇文章生成后自动进行 AI 观点分析
- 分析内容包括：观点概述、逻辑评估、数据与证据、潜在盲点、整体评价
- 采用客观中立风格，不表达个人立场
- 分析结果添加在文章末尾的"🤖 大模型观点分析"章节
- 使用 Claude API 生成分析内容

---

## [4.2.0] - 2026-04-01

### 文章内容使用简体中文

- 生成的文章内容（标题、频道、转录、观点、金句等）统一转换为简体中文
- 文件名使用简体中文（已有功能）
- 更新 SKILL.md 说明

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
