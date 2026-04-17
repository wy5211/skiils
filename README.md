# AI Video Scribe

> 将视频自动转换为排版好、通俗易懂的简体中文文章

**支持平台**：YouTube | 哔哩哔哩 | 抖音 | 以及 yt-dlp 支持的其他 1000+ 平台

## 简介

这是一个 [Claude Code](https://claude.ai/code) 技能项目，可以将多个平台的视频自动转换为结构化的简体中文文章。在 Claude Code 中粘贴视频链接即可自动触发，无需额外指令。

### 核心特性

- **智能转录** — 有字幕用字幕，无字幕自动切换 Whisper AI 转录
- **自动排版** — 段落分割、观点/金句/概念提取、智能分类
- **观点分析** — AI 客观分析文章观点的逻辑、数据支持、潜在盲点
- **AI 润色** — 将口语化转录重写为通顺易读的书面文章
- **繁转简** — 繁体中文自动转换为简体中文

## 快速开始

### 1. 安装依赖

```bash
# 基础依赖
pip install yt-dlp opencc-python-reimplemented anthropic

# 无字幕视频需要（可选）
pip install openai-whisper
brew install ffmpeg  # macOS
```

### 2. 使用

在 Claude Code 中直接粘贴视频链接即可自动触发：

```
https://www.youtube.com/watch?v=xxx
```

也可以用自然语言：

```
总结这个视频：https://www.youtube.com/watch?v=xxx
润色这篇文章
```

### 3. 直接运行脚本

```bash
# 自动检测字幕并生成文章
python3 skills/video-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=xxx"

# 强制使用 Whisper 转录
python3 skills/video-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=xxx" --whisper

# 使用更大的 Whisper 模型（更准确）
python3 skills/video-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=xxx" --whisper --model small

# 跳过自动排版
python3 skills/video-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=xxx" --no-format
```

## 工作流程

```
视频 URL
  ↓
Step 1: generate_article.py
  ├── 获取视频信息
  ├── 检测字幕 → 有字幕用字幕 / 无字幕切换 Whisper
  ├── 自动排版（段落分割、观点/金句/概念提取）
  ├── AI 观点分析
  └── 保存初始文章到 ~/Desktop/articles/YYYYMM/
  ↓
Step 2: AI 润色（Claude Code 自动执行）
  └── 读取初始文章 → 重写为通顺易读的简体中文文章 → 替换原文件
```

## 输出目录

```
~/Desktop/articles/
├── 202604/
│   ├── 01-20240515-视频标题.md
│   └── 02-20260410-另一个视频.md
└── 202605/
    └── 01-20260501-新视频.md
```

按生成月份分目录，文件名格式：`序号-视频发布日期-标题.md`

## 文章结构

### 初始文章（脚本生成）

```markdown
# [视频标题]

**📺 视频信息** — 频道、时长、发布日期、转录方式

## 📊 一句话总结

## 💡 核心观点

## 📝 详细内容（完整转录）

## 🔑 关键金句

## 📚 重要概念

## 🏷️ 标签

## 🤖 大模型观点分析
```

### 润色后文章（AI 重写）

```markdown
# [视频标题]

📺 [频道名称] · [时长] · [发布日期]

## 一句话总结

## 核心观点

## 详细内容（按主题分章节，书面语）

## 关键金句

#标签
```

## 支持平台

| 平台         | 网址                     | 字幕支持 | 备注                       |
| ------------ | ------------------------ | -------- | -------------------------- |
| **YouTube**  | youtube.com, youtu.be    | 优秀     | 原生支持最好               |
| **哔哩哔哩** | bilibili.com, b23.tv     | 良好     | 部分视频需 cookies         |
| **抖音**     | douyin.com               | 部分     | 大部分无字幕，推荐 Whisper |
| **其他**     | yt-dlp 支持的 1000+ 网站 | -        | `yt-dlp --list-extractors` |

## 项目结构

```
skills/video-to-article/
├── SKILL.md                 # 技能定义与工作流程
├── README.md                # 本文件
├── CHANGELOG.md             # 版本历史
└── scripts/
    ├── extract_subs.py      # 字幕提取（yt-dlp）
    ├── parse_vtt.py         # VTT 字幕解析
    ├── categorize.py        # 视频分类
    └── generate_article.py  # 主脚本
```

## 可选参数

| 参数             | 说明                                                      |
| ---------------- | --------------------------------------------------------- |
| `--whisper`      | 强制使用 Whisper 转录                                     |
| `--model SIZE`   | Whisper 模型：tiny / base（默认）/ small / medium / large |
| `--no-format`    | 跳过自动排版，生成原始转录                                |
| `--cookies FILE` | 指定 cookies 文件路径                                     |

## 分类标签

视频会根据标题和频道自动分类并添加标签：

| 分类         | 关键词示例                         |
| ------------ | ---------------------------------- |
| **商业财经** | 商业、经济、金融、投资、创业       |
| **技术编程** | 编程、代码、开发、Python、AI、算法 |
| **教育科普** | 科学、科普、教育、历史、物理       |
| **政治时事** | 政治、新闻、时事、社会、政策       |
| **生活娱乐** | 生活、美食、旅行、游戏、运动       |
| **其他**     | 无法明确分类的内容                 |

## 在其他项目中使用

```bash
# 复制技能目录到目标项目
cp -r skills/video-to-article /path/to/project/skills/

# 或作为全局技能
cp -r skills/video-to-article ~/.claude/skills/
```

## 故障排除

**Whisper 转录很慢** — 使用更小模型 `--model tiny` 或 `--model base`，或选择有字幕的视频。

**无法提取字幕** — 更新 yt-dlp：`pip install --upgrade yt-dlp`，检查字幕：`yt-dlp --list-subs [URL]`。

**部分视频无法访问** — 使用 cookies 参数：`--cookies cookies.txt`。

## 许可证

MIT License

## 致谢

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — 视频下载与字幕提取
- [OpenAI Whisper](https://github.com/openai/whisper) — 语音识别
- [OpenCC](https://github.com/BYVoid/OpenCC) — 繁简中文转换
- [Anthropic Claude](https://www.anthropic.com/claude) — AI 润色与观点分析
