---
name: youtube-to-article
description: "将视频自动转换为结构化的中文文章，支持多平台（YouTube、Bilibili、抖音等）"
category: content
risk: safe
source: custom
tags: "[youtube, bilibili, douyin, video, article, summarization, chinese, transcription, multi-platform]"
date_added: "2026-03-23"
---

# youtube-to-article

## Purpose

This skill converts videos from multiple platforms into well-structured Chinese articles with automatic categorization and file management. It intelligently chooses between two transcription methods:

1. **Subtitle-based transcription** (preferred) - Uses yt-dlp to extract existing subtitles
2. **Whisper AI transcription** (fallback) - When no subtitles are available, automatically uses OpenAI's Whisper to transcribe audio

**Supported Platforms**:
- YouTube (youtube.com, youtu.be)
- Bilibili (bilibili.com, b23.tv)
- Douyin (douyin.com)
- And 1000+ other platforms supported by yt-dlp

**Default Behavior**:
- Generates only one markdown file (no intermediate files)
- Automatically detects when transcript needs AI rewriting
- In Claude Code environment, automatically rewrites the article to readable format
- When rewriting is detected, automatically replaces the original file with AI-rewritten version
- Use `--no-polish` to disable AI features

The skill generates comprehensive articles following a structured template, categorizes content by topic, saves articles to organized directories, and displays content in the terminal.

## When to Use This Skill

This skill should be used when:
- User wants to convert a YouTube video into a structured article
- Video has no subtitles and needs audio transcription
- User asks to "总结这个视频", "把这个视频转成文章", or "YouTube视频转文章"
- User wants to save video content as organized, readable documentation
- User needs Chinese-language articles from video content
- User wants automatic categorization and file management

## Workflow

### Intelligent Transcription Method Selection

The skill automatically chooses the best transcription method:

```
┌─────────────────────────────────────┐
│  1. 检查视频是否有字幕              │
└──────────┬──────────────────────────┘
           │
           ├─ 有字幕 ──→ 方案A: 字幕提取（快速）
           │                      ↓
           │                 解析VTT字幕
           │                      ↓
           │                 生成文章
           │
           └─ 无字幕 ──→ 方案B: Whisper转录（需时）
                                 ↓
                              下载音频
                                 ↓
                           Whisper AI转录
                                 ↓
                              生成文章
```

### Step 1: Get Video Information

**Objective:** Get video metadata using yt-dlp with cookie support.

**Actions:**

```bash
# Check dependencies
yt-dlp --version
python3 -c "import whisper; print('Whisper installed')"

# Extract video info
yt-dlp --cookies-from-browser chrome --dump-json "$VIDEO_URL"
```

### Step 2A: Extract Subtitles (if available)

**Objective:** Extract and parse existing YouTube subtitles.

**Actions:**

```bash
# Try to extract subtitles
yt-dlp --write-subs --sub-lang zh-Hans,zh-Hant,en \
       --skip-download --cookies-from-browser chrome \
       --sub-format vtt \
       -o "/tmp/video_%(id)s" "$VIDEO_URL"
```

### Step 2B: Whisper Transcription (if no subtitles)

**Objective:** Download audio and transcribe using Whisper AI.

**Actions:**

```bash
# Download audio only
yt-dlp -f bestaudio[ext=m4a] --cookies-from-browser chrome \
       -o "/tmp/%(id)s.m4a" "$VIDEO_URL"

# Transcribe with Whisper
python3 -c "
import whisper
model = whisper.load_model('base')
result = model.transcribe('/tmp/VIDEO_ID.m4a', language='zh')
print(result['text'])
"
```

### Step 3: Parse and Clean Transcript

**Objective:** Automatically categorize the video based on title and channel.

**Actions:**

```python
from scripts.categorize import categorize_video

video_info = {
    "title": "视频标题",
    "channel": "频道名称"
}

category = categorize_video(video_info)
# Returns: "商业财经", "技术编程", "教育科普", etc.
```

### Step 4: Categorize Video

**Objective:** Create a comprehensive Chinese article following the template.

**Prompt Template:**

```markdown
你是一个专业的内容编辑，擅长将YouTube视频字幕转换为高质量的结构化文章。

任务：
1. 阅读提供的视频字幕文本
2. 理解视频的核心主题和观点
3. 按照指定模板生成结构化的中文文章

要求：
- 保持原文的观点和准确性
- 使用清晰的标题层级
- 提炼关键金句（用引用格式）
- 标注重要的概念和术语
- 生成有价值的总结
- 语言流畅，适合阅读
- 保留重要的数据和案例

请使用以下模板生成文章：

[See templates/article-template.md for full structure]
```

### Step 5: Generate Structured Article

**Objective:** Save the article to categorized directory and display in terminal.

**Actions:**

```bash
# Create articles directory structure
mkdir -p articles/商业财经 articles/技术编程 articles/教育科普 articles/政治时事 articles/生活娱乐 articles/其他

# Save article
ARTICLE_FILE="articles/${CATEGORY}/${TITLE}-${DATE}.md"
cat > "$ARTICLE_FILE" << 'EOF'
[Generated article content]
EOF

# Update index
python3 scripts/update_index.py "$ARTICLE_FILE" "$VIDEO_ID" "$CATEGORY"

# Display article
cat "$ARTICLE_FILE"
```

### Optional Step 6: Polish Article with AI

**Objective:** Convert raw transcript text into fluent, well-structured article.

**Actions:**

```bash
# Generate article with polish flag
python3 .agents/skills/youtube-to-article/scripts/generate_article.py "$VIDEO_URL" --polish

# Or polish existing article
python3 .agents/skills/article-polisher/polish_article.py <article_file_path>

# Or polish latest article
python3 .agents/skills/article-polisher/polish_article.py --latest
```

The polish mode will:
- Mark the article as ready for AI polishing
- Provide instructions for using article-polisher skill
- Generate a separate `-polished.md` file with AI-refined content

## Command-Line Options

```bash
python3 generate_article.py <YouTube_URL> [output_dir] [options]

Options:
  --whisper          Force use of Whisper transcription (even if subtitles exist)
  --model SIZE       Whisper model size (tiny/base/small/medium/large)
  --no-polish        Disable AI polishing (AI polishing is enabled by default)

Examples:
  # Auto-detect and generate AI-polished article (default behavior)
  python3 generate_article.py https://www.youtube.com/watch?v=xxx

  # Force Whisper transcription
  python3 generate_article.py https://www.youtube.com/watch?v=xxx --whisper

  # Use larger Whisper model (more accurate, slower)
  python3 generate_article.py https://www.youtube.com/watch?v=xxx --whisper --model small

  # Generate raw transcript without AI polishing
  python3 generate_article.py https://www.youtube.com/watch?v=xxx --no-polish
```

**Note**: By default, all generated articles are automatically AI-polished. The output filename will include `-polished` suffix. Use `--no-polish` to generate raw transcripts.

## Error Handling

### No Subtitles Available

```
❌ 此视频没有可用的字幕

可能的原因：
1. 视频没有字幕
2. 视频是私密的或受限制的
3. 需要登录才能访问

建议：
- 尝试使用 --cookies-from-browser 参数
- 确认视频是公开的
```

### Invalid URL

```
❌ 无效的YouTube URL

支持的格式：
- https://www.youtube.com/watch?v=VIDEO_ID
- https://youtu.be/VIDEO_ID
```

### Category Detection Fails

```
⚠️  无法自动分类，归档到"其他"类别
您可以手动指定分类：
- 商业财经
- 技术编程
- 教育科普
- 政治时事
- 生活娱乐
```

## File Structure

```
.youtube-to-article/
├── SKILL.md                 # This file
├── README.md                # User documentation
├── scripts/
│   ├── extract-subs.py      # Extract subtitles using yt-dlp
│   ├── parse-vtt.py         # Parse VTT format subtitles
│   ├── categorize.py        # Auto-categorize video topics
│   ├── generate-article.py  # Generate structured article
│   └── update-index.py      # Update article index
└── templates/
    └── article-template.md  # Article structure template
```

## Output Structure

Articles are saved with this structure:

```markdown
# [视频标题]

**📺 视频信息**
- **频道**：[频道名称]
- **时长**：[视频时长]
- **发布日期**：[发布时间]
- **视频URL**：[原始链接]
- **文章生成时间**：[生成时间戳]

---

## 📊 一句话总结

[用1-2句话概括视频核心主题]

---

## 💡 核心观点

[列出3-5个核心观点]

---

## 📝 详细内容

### [章节标题1]
[章节内容，包含要点、数据、案例]

### [章节标题2]
[继续详细内容...]

---

## 🔑 关键金句

> "[金句1]"
> "[金句2]"

---

## 📚 重要概念

- **[概念1]**：[解释]
- **[概念2]**：[解释]

---

## 📌 总结与启示

[总结视频的主要价值和启示]

---

## 🏷️ 标签

#[标签1] #[标签2] #[标签3]
```

## Directory Layout

```
articles/
├── 商业财经/
│   ├── 胖东来分掉的这40亿-2026-03-23.md
│   └── ...
├── 技术编程/
│   └── ...
├── 教育科普/
│   └── ...
├── 政治时事/
│   └── ...
├── 生活娱乐/
│   └── ...
└── 其他/
    └── index.json  # Article index database
```

## Triggers

This skill activates on:
- "总结这个视频"
- "把这个视频转成文章"
- "总结这个B站视频"
- "哔哩哔哩视频转文章"
- "抖音视频转文章"
- "视频转文章"
- "生成视频文章"
- "帮我总结这个视频"
- 任何包含视频 URL（YouTube、Bilibili、抖音等）的请求

## Requirements

### 基础要求
- **Python 3.x** (usually pre-installed)
- **yt-dlp** (`pip install yt-dlp`)
- **Browser cookies** (for accessing restricted content)

### 可选要求（用于无字幕视频）
- **openai-whisper** (`pip install openai-whisper`)
- **FFmpeg** (required for Whisper audio processing)

### First-Time Setup

```bash
# 安装基础依赖
pip install yt-dlp

# 安装 Whisper（用于无字幕视频）
pip install openai-whisper

# macOS 安装 FFmpeg
brew install ffmpeg

# Linux 安装 FFmpeg
sudo apt install ffmpeg

# 验证安装
yt-dlp --version
python3 -c "import whisper; print('✅ Whisper installed')"
ffmpeg -version | head -1
```

## Version

**Version:** 2.3.0
**Last Updated:** 2026-03-23
**Changelog:**
- v2.3.0: 实现自动AI重写，检测到缺少标点的转录文本后自动重写并替换原文件
- v2.2.0: AI润色默认启用，自动生成结构化易读文章
- v2.1.0: 添加 --polish 参数，支持AI润色转录文本生成易读文章
- v2.0.0: 集成 Whisper AI，支持无字幕视频自动转录
- v1.0.0: 初始版本，基于字幕提取
