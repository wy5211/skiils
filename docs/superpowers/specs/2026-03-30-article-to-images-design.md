# 文章转小红书卡片图 — 设计文档

**日期**: 2026-03-30
**状态**: 已批准
**关联 Skill**: video-to-article v3.0.0

## 背景

video-to-article skill 已能将视频转为排版好的 Markdown 文章。用户希望：
1. 文章长期保存为 Markdown 文件（仅 Markdown，无额外资源）
2. 后续将文章转为小红书风格的卡片图，发布到社交媒体

## 设计决策

**方案选择**: 方案 A — 文章格式不变，图片脚本智能提取

- 现有 Markdown 文章保持不变，零迁移成本
- 新增 `article_to_images.py` 脚本，按 `##` 章节自动拆分卡片
- 卡片模板用 HTML/CSS 渲染，通过 Playwright 截图输出图片

## Skill 结构变更

```
.agents/skills/video-to-article/
├── SKILL.md
├── README.md
├── CHANGELOG.md
└── scripts/
    ├── generate_article.py      # 现有：视频 → 文章
    ├── extract_subs.py           # 现有
    ├── parse_vtt.py              # 现有
    ├── categorize.py             # 现有
    ├── update_index.py           # 现有
    └── article_to_images.py      # 新增：文章 → 小红书卡片图
```

## 卡片图规格

- **尺寸**: 1080 x 1440 px（3:4 竖版，适配小红书）
- **风格**: 白底、简洁排版、无 emoji、统一字体、品牌色点缀
- **输出目录**: 与文章同目录的 `images/` 子文件夹
- **文件名**: `{序号}-{章节名}.png`

## 卡片拆分规则

按现有文章的 `##` 章节自动拆分：

| 文章章节 | 卡片类型 | 内容 |
|----------|----------|------|
| `## 📊 一句话总结` | 封面卡 | 视频标题 + 一句话总结 |
| `## 💡 核心观点` | 观点卡 | 每个观点一张卡片 |
| `## 📝 详细内容` 下的 `###` | 内容卡 | 每个子章节一张卡片 |
| `## 🔑 关键金句` | 金句卡 | 每条金句一张卡片 |
| `## 📚 重要概念` | 概念卡 | 每个概念一张卡片 |
| `## 📌 总结与启示` | 尾部卡 | 总结内容 + 标签 |

渲染时过滤掉所有 emoji。

## 技术方案

- **依赖**: `playwright`（`pip install playwright && playwright install chromium`）
- **流程**: Markdown → 结构化 HTML → 注入卡片 CSS 模板 → Playwright 截图 → 输出 PNG
- **Markdown 解析**: 使用 Python 标准库或正则按 `##`/`###` 拆分章节

## CLI 接口

```bash
python3 article_to_images.py <article.md> [options]

Options:
  --output-dir DIR    输出目录（默认与文章同目录的 images/）
  --width PX          卡片宽度（默认 1080）
  --height PX         卡片高度（默认 1440）
  --style NAME        卡片样式模板（默认 xiaohongshu）
  --dry-run           只预览拆分方案，不生成图片
```

## SKILL.md 新增内容

### 新增触发词

- "把这篇文章转成图片"
- "生成小红书卡片"
- "文章转图片"

### 新增工作流路径（路径 B）

```
Step 1: 读取指定的 .md 文章文件（或查找最新文章）
Step 2: article_to_images.py 按章节拆分 → 渲染卡片 → 保存图片
Step 3: 显示生成的图片路径和数量
```

## 新增依赖

- `playwright` — 无头浏览器，HTML/CSS 渲染为图片
- Chromium（通过 `playwright install chromium` 安装）

## 不涉及的内容

- 文章格式变更 — 现有 Markdown 格式保持不变
- 封面图下载 — 不保存视频封面，卡片封面用文字排版
- 其他平台模板 — 当前仅支持小红书 3:4 竖版，后续可扩展
- 自动发布 — 只生成图片，不涉及 API 发布
