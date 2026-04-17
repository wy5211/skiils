# Project Instructions

## Auto-trigger: video-to-article

When the user's message contains a video URL, **automatically** execute the video-to-article skill without asking for confirmation. Follow the workflow defined in `skills/video-to-article/SKILL.md`.

**Detect these URL patterns:**

- YouTube: `youtube.com/watch?v=`, `youtu.be/`
- Bilibili: `bilibili.com/video/`, `b23.tv/`
- Douyin: `douyin.com/video/`

**When a video URL is detected:**

1. Read `skills/video-to-article/SKILL.md` for the full workflow
2. Run: `python3 skills/video-to-article/scripts/generate_article.py "$VIDEO_URL"`（如使用虚拟环境需先激活）
3. 脚本输出 `ARTICLE_PATH` 和 `NEEDS_AI_POLISH` 标记后，读取文章文件并按 SKILL.md 中的润色模板重写为通顺易读的简体中文文章，完整替换原文件

## Environment

- Python 3.12+，需安装 yt-dlp、opencc、anthropic、openai-whisper（可选）
- 如使用虚拟环境，运行脚本前需先激活：`source .venv/bin/activate`
