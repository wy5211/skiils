# Project Instructions

## Auto-trigger: video-to-article

When the user's message contains a video URL, **automatically** execute the video-to-article skill without asking for confirmation. Follow the workflow defined in `.agents/skills/video-to-article/SKILL.md`.

**Detect these URL patterns:**
- YouTube: `youtube.com/watch?v=`, `youtu.be/`
- Bilibili: `bilibili.com/video/`, `b23.tv/`
- Douyin: `douyin.com/video/`

**When a video URL is detected:**
1. Read `.agents/skills/video-to-article/SKILL.md` for the full workflow
2. Follow "场景 A：用户提供视频 URL" (complete pipeline)
3. Run: `source .venv/bin/activate && python3 .agents/skills/video-to-article/scripts/generate_article.py "$VIDEO_URL"`
4. Check if NEEDS_AI_POLISH is flagged, and perform AI polish if needed
5. Update the article index: `source .venv/bin/activate && python3 .agents/skills/video-to-article/scripts/update_index.py`

## Environment

- Python venv at `.venv/` (Python 3.12, with yt-dlp, whisper installed)
- Always activate venv before running scripts: `source .venv/bin/activate`
