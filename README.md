# 视频转文章技能

> 将视频自动转换为结构化的中文文章（默认启用AI润色）

**支持平台**：YouTube | 哔哩哔哩 | 抖音 | 以及 yt-dlp 支持的其他平台

## 📖 简介

这是一个 [Claude Code](https://claude.ai/code) 技能项目，可以将多个平台的视频自动转换为结构化的中文文章。

**支持平台**：
- 📺 **YouTube** (youtube.com, youtu.be)
- 📼 **哔哩哔哩** (bilibili.com, b23.tv)
- 🎵 **抖音** (douyin.com, v.douyin.com)
- 🎬 **其他平台** - yt-dlp 支持的 1000+ 网站

### ✨ 核心特性

**智能双模式转录：**
- 📝 **字幕模式**（优先）：使用平台原生字幕，快速准确
- 🤖 **Whisper 模式**（自动）：无字幕时自动切换到 AI 转录
- 🔄 **无缝切换**：自动检测并选择最佳方案

**AI 内容增强（默认启用）：**
- ✨ **自动AI润色**：将生硬的转录文字转换为通顺易读的文章
- 📊 **智能重组**：提炼核心观点、金句、概念
- 🎯 **结构优化**：自动分段、添加层级、生成总结

从 v2.2.0 开始，所有生成的文章**默认启用AI润色**！

## ✨ 完整特性列表

### 🎬 视频处理
- 🎯 **智能字幕提取** - 使用 yt-dlp，支持浏览器 cookies（Chrome、Firefox、Safari、Edge）
- 🤖 **Whisper AI 转录** - 自动处理无字幕视频，下载音频并转录
- 🌍 **多语言支持** - 优先中文字幕（简体 > 繁体 > 英文）
- ⚡ **自动选择方案** - 有字幕用字幕，无字幕用 Whisper

### 📝 内容生成
- 📊 **结构化文章** - 完整的元信息、核心观点、详细内容、金句、总结
- ✨ **AI 文章润色** - 可选的 AI 润色，将转录转换为易读文章
- 🗂️ **智能分类** - 根据标题和频道自动归类（6大类别）
- 💾 **自动保存** - 按类别归档到 `articles/` 目录
- 🖥️ **终端显示** - 同时在终端显示文章内容
- 📑 **索引管理** - 自动更新文章索引数据库

## 🚀 快速开始

### 1. 安装依赖

```bash
# 基础依赖（必须）
pip install yt-dlp

# Whisper 和 FFmpeg（用于无字幕视频，可选但推荐）
pip install openai-whisper

# macOS 安装 FFmpeg
brew install ffmpeg

# Linux 安装 FFmpeg
sudo apt install ffmpeg
```

### 2. 使用技能

#### 方式1：自然语言触发（推荐）

在 Claude Code 中使用以下任一短语：

```bash
"总结这个视频：https://www.youtube.com/watch?v=xxx"
"把这个YouTube视频转成文章"
"帮我总结这个视频"
"视频转文章"
```

#### 方式2：直接运行脚本

```bash
# YouTube 视频
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 哔哩哔哩视频
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.bilibili.com/video/BV1xx411c7mD"

# 抖音视频
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.douyin.com/video/7000000000000000000"

# 强制使用 Whisper（适用于无字幕视频）
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  <视频URL> --whisper

# 生成原始转录（禁用AI润色）
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  <视频URL> --no-polish
```

**重要提示**：
- 默认启用AI润色，文件名会添加 `-polished` 后缀
- AI润色会自动提取核心观点、金句和概念
- 使用 `--no-polish` 可生成原始转录文本

### 3. 生成的文章结构

默认生成的AI润色文章包含：

```markdown
# 视频标题

**📺 视频信息** - 完整的元数据
- 频道、时长、发布日期、转录方式

## 📊 一句话总结
- 自动提炼的核心主题

## 💡 核心观点
1. 观点一
2. 观点二
3. 观点三

## 📝 详细内容
- 优化后的段落结构
- 易读的文字组织

## 🔑 关键金句
> 提取的精辟语句

## 📚 重要概念
- 概念解释

## 📌 总结与启示
- 可执行的总结
```

### 4. 查看生成的文章

文章会保存在 `articles/` 目录下，按分类组织：

```
articles/
├── 商业财经/
│   └── 20260321-视频标题.md  (文件名使用视频发布日期)
├── 技术编程/
│   └── 20260320-Python教程.md
├── 教育科普/
├── 政治时事/
├── 生活娱乐/
└── 其他/
    └── index.json  # 文章索引
```

**文件命名格式**: `YYYYMMDD-简体标题.md` 或 `YYYYMMDD-简体标题-polished.md`
- `YYYYMMDD`: 视频的发布日期（从平台获取）
- `简体标题`: 视频标题（繁体自动转简体，去除特殊字符）
- `-polished`: AI润色版本的后缀标记

## 🌍 支持平台

本技能支持所有 yt-dlp 支持的视频平台，包括但不限于：

| 平台 | 网址示例 | 字幕支持 | 备注 |
|------|---------|---------|------|
| **YouTube** | youtube.com, youtu.be | ✅ 优秀 | 原生支持最好 |
| **哔哩哔哩** | bilibili.com, b23.tv | ✅ 良好 | 需要登录部分视频 |
| **抖音** | douyin.com | ⚠️ 部分 | 大部分无字幕，推荐用 Whisper |
| **腾讯视频** | v.qq.com | ⚠️ 部分 | 需要登录 |
| **爱奇艺** | iqiyi.com | ⚠️ 部分 | 需要登录 |
| **优酷** | youku.com | ⚠️ 部分 | 需要登录 |
| **Twitter/X** | twitter.com | ❌ 无 | 推荐用 Whisper |
| **Vimeo** | vimeo.com | ✅ 良好 | |
| **其他** | 1000+ 网站 | - | 查看完整列表: `yt-dlp --list-extractors` |

### 不同平台的使用建议

**YouTube**：
```bash
# 最佳选择，字幕支持最好
python3 generate_article.py "https://www.youtube.com/watch?v=xxx"
```

**哔哩哔哩**：
```bash
# B站字幕支持良好
python3 generate_article.py "https://www.bilibili.com/video/BV1xx411c7mD"

# 如果需要登录（如会员视频）
# 使用浏览器 cookies
python3 generate_article.py "https://www.bilibili.com/video/BV1xx" --cookies-from-browser chrome
```

**抖音**：
```bash
# 抖音大部分视频没有字幕，推荐使用 Whisper
python3 generate_article.py "https://www.douyin.com/video/70000000" --whisper
```

**查看 yt-dlp 支持的所有平台**：
```bash
yt-dlp --list-extractors | grep -i "平台名称"
```

## 📂 项目结构

```
.
├── .agents/
│   └── skills/
│       └── youtube-to-article/      # 技能主目录
│           ├── SKILL.md             # 技能定义
│           ├── README.md            # 技能文档
│           ├── CHANGELOG.md         # 版本历史
│           ├── scripts/             # 核心脚本
│           │   ├── extract_subs.py      # 提取字幕
│           │   ├── parse_vtt.py          # 解析字幕
│           │   ├── categorize.py         # 智能分类
│           │   ├── generate_article.py   # 生成文章
│           │   └── update_index.py       # 索引管理
│           └── templates/           # 文章模板
│               └── article-template.md
├── skills/                          # 符号链接（指向 .agents/skills）
├── skills-lock.json                 # 技能安装记录
├── README.md                        # 本文件
└── .gitignore
```

## 🎯 文章结构

每篇文章都包含以下部分：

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
[核心主题概括]

---

## 💡 核心观点
- [观点1]
- [观点2]
- [观点3]

---

## 📝 详细内容
[完整的转录内容和结构化整理]

---

## 🔑 关键金句
> "[重要金句]"

---

## 📚 重要概念
- **[概念]**: [解释]

---

## 📌 总结与启示
[总结和价值]

---

## 🏷️ 标签
#标签1 #标签2
```

## 🗂️ 分类规则

视频会根据以下规则自动分类：

| 分类 | 关键词示例 |
|------|-----------|
| **商业财经** | 商业、经济、金融、投资、创业、零售、营销 |
| **技术编程** | 编程、代码、开发、Python、AI、算法、框架 |
| **教育科普** | 科学、科普、教育、历史、物理、知识、研究 |
| **政治时事** | 政治、新闻、时事、社会、政策、国际 |
| **生活娱乐** | 生活、美食、旅行、游戏、运动、健康 |
| **其他** | 无法明确分类的内容 |

## 🔧 高级用法

### Whisper 模型选择

Whisper 提供5种模型大小，可根据需求选择：

| 模型 | 速度 | 准确性 | 适用场景 |
|------|------|--------|----------|
| **tiny** | 最快 | 较低 | 快速测试 |
| **base** | 快 | 中等 | **推荐默认** |
| **small** | 中等 | 较高 | 重要内容 |
| **medium** | 慢 | 很高 | 专业用途 |
| **large** | 最慢 | 最高 | 最高精度 |

```bash
# 使用 small 模型（更准确）
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=xxx" --whisper --model small
```

### 强制使用 Whisper

即使视频有字幕，也可以强制使用 Whisper：

```bash
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  <URL> --whisper
```

### 自定义分类

```python
from youtube_to_article.scripts.categorize import categorize_video

video_info = {
    "title": "视频标题",
    "channel": "频道名称"
}

category = categorize_video(video_info)
```

### 搜索文章

```bash
# 查看索引统计
python3 .agents/skills/youtube-to-article/scripts/update_index.py

# 搜索文章
python3 .agents/skills/youtube-to-article/scripts/update_index.py search "关键词"
```

## 🌍 在其他项目中使用

### 方式1：复制技能目录

```bash
# 复制到其他项目
cp -r .agents/skills/youtube-to-article /path/to/other/project/.agents/skills/
```

### 方式2：作为全局技能使用

```bash
# 创建全局技能目录
mkdir -p ~/.claude/skills

# 复制技能
cp -r .agents/skills/youtube-to-article ~/.claude/skills/
```

### 方式3：从 GitHub 克隆

```bash
# 克隆仓库
git clone https://github.com/你的用户名/video-youtube-article.git

# 复制技能到你的项目
cp -r video-youtube-article/.agents/skills/youtube-to-article \
      你的项目/.agents/skills/
```

## ⚠️ 注意事项

1. **自动选择方案**：
   - 有字幕 → 使用字幕（快速）
   - 无字幕 → 使用 Whisper（需要时间）

2. **Whisper 转录时间**：
   - 10分钟视频约需 1-2 分钟（base 模型）
   - 30分钟视频约需 3-5 分钟
   - 首次使用会下载模型文件（约 140MB）

3. **Cookies 支持**：某些视频需要登录才能访问，技能会尝试使用浏览器 cookies

4. **字幕质量**：
   - YouTube 原生字幕最准确
   - Whisper 转录准确率约 95%（base 模型）

## 🐛 故障排除

### 问题：Whisper 转录很慢

**解决方案**：
- 使用更小的模型：`--model tiny` 或 `--model base`
- 或使用有字幕的视频

### 问题：无法提取字幕

```bash
# 更新 yt-dlp
pip install --upgrade yt-dlp

# 检查视频是否有字幕
yt-dlp --list-subs [URL]
```

### 问题：分类不准确

手动修改文章文件的分类：
```bash
mv articles/其他/文章.md articles/商业财经/文章.md
```

## 📝 待办事项

- [x] 支持无字幕视频（Whisper AI）
- [x] AI 文章润色功能
- [x] AI润色默认启用
- [ ] 支持批量处理多个视频
- [ ] 支持自定义文章模板
- [ ] 添加文章搜索和过滤功能
- [ ] 支持导出为 PDF、EPUB 等格式
- [ ] 生成文章的思维导图
- [ ] 自动检测视频语言

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 🙏 致谢

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - 强大的 YouTube 下载工具
- [OpenAI Whisper](https://github.com/openai/whisper) - 语音识别模型
- [Anthropic Claude](https://www.anthropic.com/claude) - AI 助手

---

**版本**: 2.2.0 | **最后更新**: 2026-03-23

## 版本历史

- **v2.2.0** - AI润色默认启用，自动生成结构化易读文章
- **v2.1.0** - 添加 AI 文章润色功能
- **v2.0.0** - 集成 Whisper AI，支持无字幕视频
- **v1.0.0** - 初始版本，基于字幕提取
