# video-to-article

> 将视频自动转换为排版好、通俗易懂的**简体中文**文章，并附带 AI 观点分析

**版本：** 4.3.0 | **状态：** 生产就绪

---

## 概述

**video-to-article** 将视频转换为排版好、通俗易懂的中文文章。整个流程在一个 skill 内闭环完成：

1. **提取转录** - 优先字幕提取，无字幕自动切换 Whisper AI
2. **自动排版** - 段落分割、提取观点/金句/概念
3. **AI 润色** - 将生硬转录重写为通顺易读的文章

**支持平台**：YouTube、Bilibili、抖音及 yt-dlp 支持的其他 1000+ 平台

---

## 核心特性

- **智能转录** - 优先字幕，无字幕自动 Whisper
- **自动排版** - 段落分割、观点/金句/概念提取
- **AI 观点分析** - 客观中立分析文章观点的逻辑、数据支持、潜在盲点
- **AI 润色** - 检测到生硬转录时自动重写为易读文章
- **多平台** - YouTube、Bilibili、抖音等
- **智能分类** - 根据标题和频道自动归类
- **自动保存** - 按日期归档到 `articles/YYYYMMDD/` 目录

---

## 快速开始

### 触发方式

```bash
"总结这个视频：https://www.youtube.com/watch?v=VIDEO_ID"
"把这个视频转成文章"
"润色这篇文章"
```

### 首次安装

```bash
pip install yt-dlp
pip install openai-whisper    # 可选，用于无字幕视频
brew install ffmpeg            # 可选，Whisper 需要
```

---

## 使用示例

### 示例 1：视频转文章（完整流程）

```bash
用户: 总结这个视频 https://www.youtube.com/watch?v=mVfknXFlj0w
```

```
[████████████████████] 100% - 处理完成
✅ 检测到字幕，使用字幕提取方案
🔄 正在自动排版...
📊 视频时长: 12:34
🗂️  分类: 商业财经
💾 已保存: articles/20260330/01-20260321-胖东来分掉的这40亿-....md

============================================================
NEEDS_AI_POLISH
============================================================
ARTICLE_PATH: articles/20260330/01-20260321-xxx.md
REASON: 转录文字缺少标点符号，需要AI润色为易读文章
============================================================

→ Claude Code 自动执行 AI 润色，将生硬转录重写为通顺文章
→ 润色后直接替换原文件
```

### 示例 2：仅润色已有文章

```bash
用户: 润色这篇文章 articles/20260330/01-xxx.md
```

```
→ Claude Code 读取文章
→ 提取转录文本
→ 重写为易读文章
→ 替换原文件
```

### 示例 3：无字幕视频

```
⚠️  未检测到字幕
🔄 自动切换到 Whisper 转录方案
📥 下载音频...
🤖 加载 Whisper 模型 (base)...
🎙️ 正在转录音频...
✅ Whisper 转录完成: 15234 字符
```

---

## 命令行参数

```bash
python3 generate_article.py <视频URL> [output_dir] [options]

Options:
  --whisper          强制使用 Whisper 转录
  --model SIZE       Whisper 模型大小 (tiny/base/small/medium/large)
  --no-format        跳过自动排版
  --ai-rewrite       强制标记需要 AI 润色
```

---

## 文件组织

```
articles/
├── 202603/
│   ├── 01-20260330-视频标题.md
│   └── 02-20260328-另一个视频标题.md
└── 202604/
    ├── 01-20250312-某视频标题.md
    └── 02-20251110-另一个视频标题.md
```

---

## 技术要求

- **Python 3.x**
- **yt-dlp** (`pip install yt-dlp`)
- **anthropic** (`pip install anthropic`)
- **openai-whisper** (可选, `pip install openai-whisper`)
- **FFmpeg** (可选, Whisper 需要)

---

## 致谢

- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - 视频下载工具
- **[openai-whisper](https://github.com/openai/whisper)** - 语音识别模型
- **Anthropic Claude** - AI 文章润色

---

**版本 4.3.0 | 最后更新：2026年4月**
