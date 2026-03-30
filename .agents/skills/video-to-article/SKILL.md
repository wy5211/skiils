---
name: video-to-article
description: "将视频自动转换为排版好、通俗易懂的中文文章，支持多平台（YouTube、Bilibili、抖音等）"
category: content
risk: safe
source: custom
tags: "[youtube, bilibili, douyin, video, article, summarization, chinese, transcription, multi-platform, polish]"
date_added: "2026-03-23"
---

# video-to-article

## Purpose

将视频转换为排版好、通俗易懂的中文文章。整个流程在一个 skill 内闭环完成：

1. **提取转录** - 字幕优先，无字幕自动 Whisper
2. **自动排版** - 段落分割、提取观点/金句/概念
3. **AI 润色** - 将生硬转录重写为通顺易读的文章
4. **文章转图** - 将文章转为小红书风格卡片图

**Supported Platforms**: YouTube, Bilibili, 抖音, 及 yt-dlp 支持的其他 1000+ 平台

## When to Use This Skill

- 用户提供视频 URL 并要求转换/总结/生成文章
- 用户提供已生成的文章文件并要求润色/重写
- 用户要求将文章转为社交媒体图片
- 触发词："总结这个视频"、"视频转文章"、"润色这篇文章"、"文章转图片"等

## Workflow

### 场景 A：用户提供视频 URL（完整流程）

```
Step 1: generate_article.py → 提取转录 + 自动排版 → 生成初始文章
Step 2: 读脚本输出，检查是否包含 NEEDS_AI_POLISH 标记
Step 3: 如需要 → 执行 AI 润色 → 替换原文件
        如不需要 → 文章已完成
```

#### Step 1: 生成初始文章

```bash
python3 .agents/skills/video-to-article/scripts/generate_article.py "$VIDEO_URL"
```

脚本会自动：
- 检测字幕可用性，无字幕则切换 Whisper
- 自动排版（段落分割、观点/金句/概念提取）
- 分类保存到 `articles/` 目录
- 如果转录文本缺少标点（标点比例 < 2%），输出中会包含 `NEEDS_AI_POLISH` 标记

**可选参数：**
- `--whisper` 强制使用 Whisper 转录
- `--model SIZE` 选择 Whisper 模型大小
- `--no-format` 跳过自动排版
- `--ai-rewrite` 强制标记需要 AI 润色

#### Step 2: 判断是否需要 AI 润色

读脚本的输出。如果看到以下标记，说明需要执行 Step 3：

```
============================================================
NEEDS_AI_POLISH
============================================================
ARTICLE_PATH: articles/商业财经/20260321-xxx.md
REASON: 转录文字缺少标点符号，需要AI润色为易读文章
============================================================
```

#### Step 3: AI 润色文章

读取 `ARTICLE_PATH` 指向的文章文件，提取"详细内容 > 完整转录"部分，按以下要求重写：

**润色要求：**

1. **语言润色**：将口语化的转录转换为书面语，使文章通俗易懂
2. **逻辑重组**：整理内容逻辑，按主题划分清晰的章节
3. **信息提取**：保留核心信息、数据和案例
4. **去除冗余**：删除重复、无意义的口语表达（"那个"、"就是说"、"然后"等）
5. **添加标点**：确保段落有正确的标点符号

**润色后的文章结构：**

```markdown
# [视频标题]

**📺 视频信息**
- **频道**: [频道名称]
- **时长**: [视频时长]
- **发布日期**: [发布时间]
- **视频URL**: [原始链接]
- **文章生成时间**: [生成时间戳]

---

## 📊 一句话总结

[用1-2句话概括视频核心主题]

---

## 💡 核心观点

1. **[观点1标题]**: [详细解释，包含例子或数据]
2. **[观点2标题]**: [详细解释]
3. **[观点3标题]**: [详细解释]

---

## 📝 详细内容

### [章节1标题]

[润色后的内容，语言通顺，每段2-4句话]

### [章节2标题]

[继续...]

---

## 🔑 关键金句

> "[提炼出的精辟语句]"

---

## 📚 重要概念

- **[概念1]**: [简明解释]
- **[概念2]**: [简明解释]

---

## 📌 总结与启示

[总结视频的核心价值，给出可执行的启示]

---

## 🏷️ 标签

#标签1 #标签2 #标签3
```

**注意事项：**
- 不要添加视频中没有的信息
- 保持客观，不夸大其词
- 数据和事实要准确
- 使用简洁明了的语言

完成后将润色后的内容写回原文件（替换 `## 📝 详细内容` 到 `## 🔑 关键金句` 之间的部分），同时更新 `📊 一句话总结`、`💡 核心观点`、`📌 总结与启示` 等章节。

---

### 场景 B：用户提供文章文件（仅润色）

当用户说"润色这篇文章"并提供文件路径，或说"润色最新的文章"时：

1. 读取指定的文章文件（或查找 `articles/` 下最新的 `.md` 文件）
2. 提取"详细内容"中的转录文本
3. 按 Step 3 的润色要求重写
4. 替换原文件

```bash
# 查找最新文章
find articles/ -name "*.md" -type f -exec ls -t {} + | head -1
```

---

### 场景 C：文章转小红书卡片图

当用户说"把这篇文章转成图片"、"生成小红书卡片"时：

1. 找到文章文件（用户指定或查找 `articles/` 下最新的 `.md` 文件）
2. 运行 `article_to_images.py` 生成卡片图
3. 显示生成的图片路径

```bash
# 生成卡片图（默认 1080x1440，保存到文章同目录的 images/ 子文件夹）
python3 .agents/skills/video-to-article/scripts/article_to_images.py <article.md>

# 预览拆分方案（不生成图片）
python3 .agents/skills/video-to-article/scripts/article_to_images.py <article.md> --dry-run

# 自定义尺寸
python3 .agents/skills/video-to-article/scripts/article_to_images.py <article.md> --width 1080 --height 1440
```

脚本会自动按文章的 `##` 章节拆分为多张卡片：
- 封面卡：视频标题 + 一句话总结
- 观点卡：每个核心观点一张
- 内容卡：详细内容的每个子章节一张
- 金句卡：每条关键金句一张
- 概念卡：每个重要概念一张
- 尾部卡：总结 + 标签

---

## Error Handling

### 无字幕可用

脚本会自动切换到 Whisper 转录。如果 Whisper 也未安装：

```
建议：
1. pip install openai-whisper
2. brew install ffmpeg
```

### Invalid URL

```
无法识别的视频 URL

支持的格式：
- YouTube: https://www.youtube.com/watch?v=VIDEO_ID, https://youtu.be/VIDEO_ID
- Bilibili: https://www.bilibili.com/video/BVxxxxx, https://b23.tv/xxxxx
- 抖音: https://www.douyin.com/video/xxxxx
- 以及 yt-dlp 支持的其他平台
```

### Category Detection Fails

归档到"其他"类别，用户可手动移动。

## File Structure

```
.agents/skills/video-to-article/
├── SKILL.md                 # This file
├── README.md                # User documentation
├── CHANGELOG.md             # Version history
└── scripts/
    ├── extract_subs.py      # Extract subtitles using yt-dlp
    ├── parse_vtt.py         # Parse VTT format subtitles
    ├── categorize.py        # Auto-categorize video topics
    ├── generate_article.py  # Main script: generate structured article
    ├── article_to_images.py  # Article to Xiaohongshu card images
    └── update_index.py      # Update article index
```

## Directory Layout

```
articles/
├── 商业财经/
├── 技术编程/
├── 教育科普/
├── 政治时事/
├── 生活娱乐/
├── 其他/
└── index.json
```

## Triggers

This skill activates on:
- "总结这个视频" / "帮我总结这个视频"
- "把这个视频转成文章" / "视频转文章" / "生成视频文章"
- "总结这个B站视频" / "哔哩哔哩视频转文章" / "抖音视频转文章"
- "润色这篇文章" / "重写这篇文章" / "把转录改成易读文章"
- "优化文章内容" / "整理视频文章"
- "把这篇文章转成图片" / "文章转图片" / "生成小红书卡片"
- 任何包含视频 URL（YouTube、Bilibili、抖音等）的请求

## Requirements

### 基础要求
- **Python 3.x**
- **yt-dlp** (`pip install yt-dlp`)
- **Browser cookies** (for accessing restricted content)

### 可选（无字幕视频）
- **openai-whisper** (`pip install openai-whisper`)
- **FFmpeg** (`brew install ffmpeg`)

### 可选（文章转图片）
- **playwright** (`pip install playwright && playwright install chromium`)

### First-Time Setup

```bash
pip install yt-dlp
pip install openai-whisper    # 可选
brew install ffmpeg            # 可选
pip install playwright && playwright install chromium  # 可选
```

## Version

**Version:** 3.1.0
**Last Updated:** 2026-03-30
