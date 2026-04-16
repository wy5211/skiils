---
name: video-to-article
description: "将视频自动转换为排版好、通俗易懂的中文文章，支持多平台（YouTube、Bilibili、抖音等）。当用户发送包含 youtube.com、youtu.be、bilibili.com、b23.tv、douyin.com 链接的消息时自动触发"
category: content
risk: safe
source: custom
tags: "[youtube, bilibili, douyin, video, article, summarization, chinese, transcription, multi-platform, polish]"
date_added: "2026-03-23"
---

# video-to-article

## Purpose

将视频转换为排版好、通俗易懂的**简体中文**文章。整个流程在一个 skill 内闭环完成：

1. **提取转录** - 字幕优先，无字幕自动 Whisper
2. **自动排版** - 段落分割、提取观点/金句/概念
3. **观点分析** - AI 客观分析文章观点的逻辑、数据支持、潜在盲点
4. **AI 润色** - 将生硬转录重写为通顺易读的文章

**Supported Platforms**: YouTube, Bilibili, 抖音, 及 yt-dlp 支持的其他 1000+ 平台

## When to Use This Skill

- 用户消息中包含视频 URL（youtube.com、youtu.be、bilibili.com、b23.tv、douyin.com 等），**无需附加任何指令，直接触发**
- 用户提供视频 URL 并要求转换/总结/生成文章
- 用户提供已生成的文章文件并要求润色/重写
- 触发词："总结这个视频"、"视频转文章"、"润色这篇文章"等

## Workflow

### 场景 A：用户提供视频 URL（完整流程）

```
Step 1: generate_article.py → 提取转录 + 自动排版 + 观点分析 → 生成初始文章
Step 2: 读脚本输出，检查 NEEDS_AI_POLISH 标记（所有文章都会标记）
Step 3: 执行 AI 润色 → 替换原文件
```

**重要说明：**
- **AI 润色是可选步骤**，只有用户明确要求"需要AI润色"或"润色这篇文章"时才执行
- 脚本生成的初始文章只是结构化的转录文本，需要 AI 重写为通顺易读的文章
- AI 润色是必须步骤，不是可选步骤

**新增：观点分析**
- 每篇文章生成后自动进行 AI 观点分析
- 分析内容包括：观点概述、逻辑评估、数据与证据、潜在盲点、整体评价
- 采用客观中立风格，不表达个人立场
- 分析结果添加在文章末尾的"🤖 大模型观点分析"章节

#### Step 1: 生成初始文章

```bash
python3 .agents/skills/video-to-article/scripts/generate_article.py "$VIDEO_URL"
```

脚本会自动：
- 检测字幕可用性，无字幕则切换 Whisper
- 自动排版（段落分割、观点/金句/概念提取）
- 按日期保存到 `articles/YYYYMMDD/` 目录
- 完成后输出文章路径

**可选参数：**
- `--whisper` 强制使用 Whisper 转录
- `--model SIZE` 选择 Whisper 模型大小
- `--no-format` 跳过自动排版

#### Step 2: 确认文章生成成功

读脚本的输出，确认文章已生成：

```
============================================================
ARTICLE_GENERATED
============================================================
ARTICLE_PATH: articles/20260330/01-20260321-xxx.md
============================================================
```

#### Step 3: AI 润色文章（可选）

**只有用户明确要求时才执行此步骤。**

如果用户说"需要AI润色"、"润色这篇文章"或"帮我润色"，则读取 `ARTICLE_PATH` 指向的文章文件，按以下要求润色。

读取 `ARTICLE_PATH` 指向的文章文件，提取转录内容和视频信息，按以下要求润色为通顺易读的文章。

**核心原则：去除废话，保留有价值的信息，长度由内容决定。**

**润色要求：**

1. **语言要求**：**必须输出简体中文**。即使视频原内容为繁体中文，润色后的文章也必须转换为简体中文
2. **语言润色**：将口语化的转录转换为书面语，使文章通俗易懂
3. **去除冗余**：删除过渡词（"那个"、"就是说"、"然后"、"其实"）、重复内容、无意义的寒暄
4. **信息保留**：保留关键数据、案例、论据和逻辑链条，不要为了精简而丢失有价值的信息
5. **逻辑重组**：整理内容逻辑，按主题划分清晰的章节
6. **观点展开**：核心观点可以适当展开（2-3句话），包含关键数据或案例，不要硬压缩为一句话
7. **金句精选**：保留真正精辟的金句，最多 5 条

**润色后的文章结构（完整替换原文件）：**

```markdown
# [视频标题]

📺 [频道名称] · [时长] · [发布日期]

## 一句话总结

[1-2句话概括核心主题]

## 核心观点

1. **[观点标题]** — [适当展开，2-3句话，包含关键数据或案例]
2. **[观点标题]** — [适当展开]
...

## 详细内容

### [章节1标题]

[润色后的内容，语言通顺，每段2-4句话]

### [章节2标题]

[继续...]

## 关键金句

> "[金句1]"
> "[金句2]"
...

#标签1 #标签2 #标签3
```

**注意事项：**
- 不要添加视频中没有的信息
- 保持客观，不夸大其词
- 数据和事实要准确
- 观点和详细内容适度展开，不硬压缩
- 长度由内容决定，不设硬性字数上限

完成后用上述模板完整替换原文件内容。

---

### 场景 B：用户要求AI润色文章

**只有用户明确说"需要AI润色"、"润色这篇文章"、"润色最新文章"时才执行此场景。**

当用户要求润色时：

1. 读取指定的文章文件（或查找 `articles/` 下最新的 `.md` 文件）
2. 提取文章中的内容/转录文本
3. 按场景 A Step 3 的润色要求和模板重写
4. 用润色后的内容完整替换原文件

**注意：** AI润色会大幅改变文章的表达方式，将口语化转录转换为书面语。如果用户希望保持原汁原味的转录内容，不建议执行此步骤。

```bash
# 查找最新文章
find articles/ -name "*.md" -type f -exec ls -t {} + | head -1
```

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
    └── update_index.py      # Update article index
```

## Directory Layout

```
articles/
├── 202603/
│   ├── 01-20260330-视频标题.md
│   └── 02-20260328-另一个视频标题.md
├── 202604/
│   ├── 01-20250312-某视频标题.md
│   └── 02-20251110-另一个视频标题.md
└── index.json
```

按生成月份分目录，文件名格式：`序号-视频发布日期-标题.md`（序号自动递增）

## Triggers

This skill activates on:
- 用户消息中直接包含视频链接（**最高优先级**）：
  - YouTube: `youtube.com/watch?v=`、`youtu.be/`
  - Bilibili: `bilibili.com/video/`、`b23.tv/`
  - 抖音: `douyin.com/video/`
  - 其他 yt-dlp 支持的平台链接
- "总结这个视频" / "帮我总结这个视频"
- "把这个视频转成文章" / "视频转文章" / "生成视频文章"
- "总结这个B站视频" / "哔哩哔哩视频转文章" / "抖音视频转文章"
- "需要AI润色" / "润色这篇文章" / "重写这篇文章" / "把转录改成易读文章"
- "优化文章内容" / "整理视频文章"

## Requirements

### 基础要求
- **Python 3.x**
- **yt-dlp** (`pip install yt-dlp`)
- **Browser cookies** (for accessing restricted content)

### 可选（无字幕视频）
- **openai-whisper** (`pip install openai-whisper`)
- **FFmpeg** (`brew install ffmpeg`)

### First-Time Setup

```bash
pip install yt-dlp
pip install openai-whisper    # 可选
brew install ffmpeg            # 可选
```

## Version

**Version:** 4.6.0
**Last Updated:** 2026-04-13
**Changes:**
- **强制输出简体中文**：AI润色后的文章必须使用简体中文，即使视频原内容为繁体中文
- AI 润色改为可选步骤，只有用户明确要求时才执行
- 默认生成结构化转录文章，保持原文表达方式
