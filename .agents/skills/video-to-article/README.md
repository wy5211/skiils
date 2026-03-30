# video-to-article

> 将视频自动转换为排版好、通俗易懂的中文文章，并支持转为小红书风格卡片图

**版本：** 3.1.0 | **状态：** 生产就绪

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
- **AI 润色** - 检测到生硬转录时自动重写为易读文章
- **文章转图** - 将文章转为小红书风格卡片图（1080x1440）
- **多平台** - YouTube、Bilibili、抖音等
- **智能分类** - 根据标题和频道自动归类
- **自动保存** - 按类别归档到 `articles/` 目录

---

## 快速开始

### 触发方式

```bash
"总结这个视频：https://www.youtube.com/watch?v=VIDEO_ID"
"把这个视频转成文章"
"润色这篇文章"
"把这篇文章转成图片"
"生成小红书卡片"
```

### 首次安装

```bash
pip install yt-dlp
pip install openai-whisper    # 可选，用于无字幕视频
brew install ffmpeg            # 可选，Whisper 需要
pip install playwright && playwright install chromium  # 可选，文章转图片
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
💾 已保存: articles/商业财经/20260321-胖东来分掉的这40亿-....md

============================================================
NEEDS_AI_POLISH
============================================================
ARTICLE_PATH: articles/商业财经/20260321-xxx.md
REASON: 转录文字缺少标点符号，需要AI润色为易读文章
============================================================

→ Claude Code 自动执行 AI 润色，将生硬转录重写为通顺文章
→ 润色后直接替换原文件
```

### 示例 2：仅润色已有文章

```bash
用户: 润色这篇文章 articles/商业财经/xxx.md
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

### 示例 4：文章转小红书卡片图

```bash
用户: 把这篇文章转成图片 articles/商业财经/xxx.md
```

```
标题: 胖东来分掉的这40亿
频道: 某某频道
卡片数量: 10

正在生成卡片图...
  [1/10] 01-胖东来分掉的这40亿.png
  [2/10] 02-核心观点.png
  [3/10] 03-详细内容.png
  ...

已生成 10 张卡片图:
  articles/商业财经/images/01-胖东来分掉的这40亿.png
  articles/商业财经/images/02-核心观点.png
  ...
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

```bash
python3 article_to_images.py <article.md> [options]

Options:
  --output-dir DIR    输出目录（默认与文章同目录的 images/）
  --width PX          卡片宽度（默认 1080）
  --height PX         卡片高度（默认 1440）
  --dry-run           只预览拆分方案，不生成图片
```

---

## 文件组织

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

---

## 技术要求

- **Python 3.x**
- **yt-dlp** (`pip install yt-dlp`)
- **openai-whisper** (可选, `pip install openai-whisper`)
- **FFmpeg** (可选, Whisper 需要)
- **playwright** (可选, `pip install playwright && playwright install chromium`)

---

## 致谢

- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - 视频下载工具
- **[openai-whisper](https://github.com/openai/whisper)** - 语音识别模型
- **Anthropic Claude** - AI 文章润色

---

**版本 3.1.0 | 最后更新：2026年3月**
