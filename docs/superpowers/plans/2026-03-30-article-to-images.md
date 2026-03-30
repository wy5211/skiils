# 文章转小红书卡片图 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 新增 `article_to_images.py` 脚本，将 Markdown 文章按章节拆分为小红书风格的多张卡片图。

**Architecture:** 读取 Markdown → 按 `##`/`###` 章节拆分为卡片数据 → 每张卡片渲染为 HTML+CSS → Playwright 截图输出 PNG。

**Tech Stack:** Python 3, Playwright (HTML→PNG), 正则解析 Markdown

---

### Task 1: 创建 article_to_images.py — Markdown 解析与卡片拆分

**Files:**
- Create: `.agents/skills/video-to-article/scripts/article_to_images.py`

- [ ] **Step 1: 创建脚本骨架，实现 Markdown 章节拆分**

```python
#!/usr/bin/env python3
"""
将 Markdown 文章按章节拆分为卡片数据，渲染为小红书风格图片。
"""
import sys
import re
import argparse
from pathlib import Path


def strip_emoji(text):
    """移除 emoji 字符"""
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\U0001f926-\U0001f937"
        "\U00010000-\U0010ffff"
        "\u2640-\u2642"
        "\u2600-\u2B55"
        "\u200d"
        "\u23cf"
        "\u23e9"
        "\u231a"
        "\ufe0f"
        "\u3030"
        "]+",
        flags=re.UNICODE,
    )
    return emoji_pattern.sub("", text).strip()


def parse_article(article_path):
    """
    解析 Markdown 文章，提取元信息和章节内容。

    Returns:
        dict: {
            'title': str,
            'channel': str,
            'cards': [{'type': str, 'title': str, 'content': str}]
        }
    """
    with open(article_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")

    # 提取 H1 标题
    title = ""
    for line in lines:
        if line.startswith("# ") and not line.startswith("## "):
            title = line[2:].strip()
            break

    # 提取频道名
    channel = ""
    for line in lines:
        if "频道" in line and "**" in line:
            match = re.search(r"\*\*频道\*\*[：:]\s*(.+)", line)
            if match:
                channel = match.group(1).strip()
            break

    title = strip_emoji(title)

    # 按 ## 拆分章节
    cards = []
    current_h2_title = ""
    current_h2_type = ""
    current_h2_content = []

    for line in lines:
        if line.startswith("## "):
            # 保存上一个 H2 章节
            if current_h2_title:
                cards.append({
                    "type": current_h2_type,
                    "title": strip_emoji(current_h2_title),
                    "content": "\n".join(current_h2_content).strip(),
                })

            raw_title = line[3:].strip()
            current_h2_type = raw_title  # 保留原始 emoji 标题用于类型判断
            current_h2_title = raw_title
            current_h2_content = []
        elif line.startswith("---"):
            continue
        elif line.startswith("*本文由") or line.startswith("*✨") or line.startswith("*💡"):
            continue
        else:
            current_h2_content.append(line)

    # 保存最后一个 H2 章节
    if current_h2_title:
        cards.append({
            "type": current_h2_type,
            "title": strip_emoji(current_h2_title),
            "content": "\n".join(current_h2_content).strip(),
        })

    return {"title": title, "channel": channel, "cards": cards}


def build_card_list(article_data):
    """
    将解析后的文章数据转换为最终的卡片列表。
    封面卡(标题+一句话总结) + 内容卡 + 尾部卡(总结+标签)

    Returns:
        list[dict]: [{'card_type': str, 'title': str, 'body': str}]
    """
    cards = []
    title = article_data["title"]
    channel = article_data["channel"]
    sections = article_data["cards"]

    for section in sections:
        raw_type = section["type"]
        content = strip_emoji(section["content"])
        sec_title = section["title"]

        # 一句话总结 → 封面卡
        if "一句话总结" in raw_type:
            cards.append({
                "card_type": "cover",
                "title": title,
                "body": content,
            })
        # 核心观点 → 每个观点一张卡
        elif "核心观点" in raw_type:
            points = re.split(r"\n(?=\d+\.)", content)
            for point in points:
                point = point.strip()
                if point:
                    cards.append({
                        "card_type": "point",
                        "title": "核心观点",
                        "body": point,
                    })
        # 详细内容 → 按 ### 拆分子章节
        elif "详细内容" in raw_type:
            subsections = re.split(r"\n(?=### )", content)
            for sub in subsections:
                sub = sub.strip()
                if not sub:
                    continue
                # 提取 ### 标题
                sub_title = ""
                sub_body = sub
                if sub.startswith("### "):
                    parts = sub.split("\n", 1)
                    sub_title = strip_emoji(parts[0][4:].strip())
                    sub_body = parts[1].strip() if len(parts) > 1 else ""
                if sub_body:
                    cards.append({
                        "card_type": "content",
                        "title": sub_title or "详细内容",
                        "body": sub_body,
                    })
        # 关键金句 → 每条一张卡
        elif "关键金句" in raw_type:
            quotes = re.findall(r'>\s*"(.+?)"', content, re.DOTALL)
            if not quotes:
                quotes = re.findall(r'>\s*(.+)', content)
            for quote in quotes:
                quote = quote.strip()
                if quote:
                    cards.append({
                        "card_type": "quote",
                        "title": "关键金句",
                        "body": quote,
                    })
        # 重要概念 → 每个概念一张卡
        elif "重要概念" in raw_type:
            concepts = re.findall(r"-\s*\*\*(.+?)\*\*[：:]\s*(.+)", content)
            for name, explanation in concepts:
                cards.append({
                    "card_type": "concept",
                    "title": name.strip(),
                    "body": explanation.strip(),
                })
        # 总结与启示 → 尾部卡
        elif "总结" in raw_type:
            cards.append({
                "card_type": "summary",
                "title": "总结与启示",
                "body": content,
            })
        # 标签 → 附加到尾部卡
        elif "标签" in raw_type:
            tags = re.findall(r"#(\S+)", content)
            if tags and cards:
                last = cards[-1]
                last["tags"] = tags

    # 如果没有生成封面卡，用文章标题创建一张
    if not cards or cards[0]["card_type"] != "cover":
        cards.insert(0, {
            "card_type": "cover",
            "title": title,
            "body": "",
        })

    return cards


if __name__ == "__main__":
    # 测试解析
    if len(sys.argv) < 2:
        print("用法: python article_to_images.py <article.md> [--dry-run]")
        sys.exit(1)

    article_path = Path(sys.argv[1])
    if not article_path.exists():
        print(f"文件不存在: {article_path}")
        sys.exit(1)

    article_data = parse_article(article_path)
    card_list = build_card_list(article_data)

    print(f"标题: {article_data['title']}")
    print(f"频道: {article_data['channel']}")
    print(f"卡片数量: {len(card_list)}")
    print()
    for i, card in enumerate(card_list):
        body_preview = card["body"][:60].replace("\n", " ") + ("..." if len(card["body"]) > 60 else "")
        print(f"  卡片 {i+1}: [{card['card_type']}] {card['title']}")
        print(f"    {body_preview}")
```

- [ ] **Step 2: 验证脚本可运行**

Run: `python3 .agents/skills/video-to-article/scripts/article_to_images.py --help`
Expected: 输出用法信息

- [ ] **Step 3: Commit**

```bash
git add .agents/skills/video-to-article/scripts/article_to_images.py
git commit -m "feat: add article_to_images.py with Markdown parsing and card splitting"
```

---

### Task 2: 实现 HTML/CSS 卡片渲染与 Playwright 截图

**Files:**
- Modify: `.agents/skills/video-to-article/scripts/article_to_images.py`

- [ ] **Step 1: 添加卡片 HTML 模板和 CSS 样式**

在 `article_to_images.py` 中添加：

```python
CARD_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
@page { size: 1080px 1440px; margin: 0; }
body {
    width: 1080px;
    height: 1440px;
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: #ffffff;
    overflow: hidden;
}
.card {
    width: 1080px;
    height: 1440px;
    padding: 80px 72px;
    display: flex;
    flex-direction: column;
    position: relative;
}
/* 顶部装饰线 */
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 8px;
    background: linear-gradient(90deg, #FF6B6B, #FF8E53);
}
/* 底部页码 */
.card-number {
    position: absolute;
    bottom: 40px; right: 72px;
    font-size: 28px;
    color: #999;
}
/* 封面卡 */
.cover-title {
    font-size: 52px;
    font-weight: 700;
    line-height: 1.4;
    color: #1a1a1a;
    margin-top: 120px;
    flex: 1;
}
.cover-body {
    font-size: 36px;
    line-height: 1.6;
    color: #666;
    margin-top: 60px;
}
.cover-channel {
    font-size: 28px;
    color: #999;
    margin-top: auto;
}
/* 内容卡标题 */
.section-label {
    font-size: 24px;
    color: #FF6B6B;
    font-weight: 600;
    letter-spacing: 2px;
    margin-bottom: 20px;
}
.card-title {
    font-size: 44px;
    font-weight: 700;
    line-height: 1.4;
    color: #1a1a1a;
    margin-bottom: 40px;
}
/* 正文 */
.card-body {
    font-size: 32px;
    line-height: 1.8;
    color: #333;
    flex: 1;
    overflow: hidden;
}
.card-body p {
    margin-bottom: 24px;
}
/* 金句卡 */
.quote-mark {
    font-size: 80px;
    color: #FF6B6B;
    line-height: 1;
    margin-bottom: 20px;
}
.quote-body {
    font-size: 36px;
    line-height: 1.8;
    color: #333;
    font-style: italic;
    flex: 1;
    display: flex;
    align-items: center;
    padding: 0 20px;
}
/* 概念卡 */
.concept-name {
    font-size: 40px;
    font-weight: 700;
    color: #FF6B6B;
    margin-bottom: 32px;
}
/* 标签 */
.tags {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    margin-top: auto;
}
.tag {
    font-size: 24px;
    color: #FF6B6B;
    background: #FFF0F0;
    padding: 8px 24px;
    border-radius: 24px;
}
"""


def render_card_html(card, index, total):
    """将单张卡片数据渲染为完整 HTML 页面"""
    card_type = card["card_type"]

    if card_type == "cover":
        inner = f"""
        <div class="section-label">视频笔记</div>
        <div class="cover-title">{card['title']}</div>
        <div class="cover-body">{card['body']}</div>
        <div class="cover-channel">{card.get('channel', '')}</div>
        """
    elif card_type == "quote":
        inner = f"""
        <div class="section-label">{card['title']}</div>
        <div class="quote-mark">"</div>
        <div class="quote-body">{card['body']}</div>
        """
    elif card_type == "concept":
        inner = f"""
        <div class="section-label">重要概念</div>
        <div class="concept-name">{card['title']}</div>
        <div class="card-body">{card['body']}</div>
        """
    else:
        # point, content, summary 通用布局
        body_html = card["body"].replace("\n\n", "</p><p>").replace("\n", "<br>")
        body_html = f"<p>{body_html}</p>"
        inner = f"""
        <div class="section-label">{card['title']}</div>
        <div class="card-body">{body_html}</div>
        """

    # 标签
    tags_html = ""
    if card.get("tags"):
        tag_items = "".join(f'<span class="tag">#{t}</span>' for t in card["tags"])
        tags_html = f'<div class="tags">{tag_items}</div>'

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{CARD_CSS}</style></head>
<body>
<div class="card">
    {inner}
    {tags_html}
    <div class="card-number">{index + 1} / {total}</div>
</div>
</body></html>"""
```

- [ ] **Step 2: 添加 Playwright 截图功能**

```python
def render_cards_to_images(cards, output_dir, width=1080, height=1440):
    """
    使用 Playwright 将卡片渲染为 PNG 图片。

    Args:
        cards: 卡片列表
        output_dir: 输出目录
        width: 卡片宽度
        height: 卡片高度

    Returns:
        list[str]: 生成的图片文件路径列表
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright 未安装，请运行：")
        print("  pip install playwright")
        print("  playwright install chromium")
        return []

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    image_paths = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for i, card in enumerate(cards):
            html = render_card_html(card, i, len(cards))
            img_path = output_dir / f"{i+1:02d}-{sanitize_filename(card['title'])}.png"

            page = browser.new_page(viewport={"width": width, "height": height})
            page.set_content(html)
            page.screenshot(path=str(img_path), full_page=False)
            page.close()

            image_paths.append(str(img_path))
            print(f"  [{i+1}/{len(cards)}] {img_path.name}")

        browser.close()

    return image_paths


def sanitize_filename(name, max_length=40):
    """清理文件名"""
    name = strip_emoji(name)
    cleaned = re.sub(r'[\\/:*?"<>|]', '', name)
    cleaned = re.sub(r'\s+', '-', cleaned)
    return cleaned[:max_length] if cleaned else "card"
```

- [ ] **Step 3: 更新 `__main__` 入口，整合完整流程**

更新 `if __name__ == "__main__"` 部分，加入 `--dry-run`、`--output-dir`、`--width`、`--height` 参数，以及非 dry-run 模式下调用 `render_cards_to_images`。

- [ ] **Step 4: 验证 Playwright 已安装**

Run: `python3 -c "from playwright.sync_api import sync_playwright; print('OK')"`
Expected: `OK`（如果未安装则提示用户安装）

- [ ] **Step 5: Commit**

```bash
git add .agents/skills/video-to-article/scripts/article_to_images.py
git commit -m "feat: add card rendering and Playwright screenshot to article_to_images.py"
```

---

### Task 3: 更新 SKILL.md — 新增场景 C（文章转图片）

**Files:**
- Modify: `.agents/skills/video-to-article/SKILL.md`

- [ ] **Step 1: 在 Workflow 中新增场景 C**

在 SKILL.md 的 `场景 B` 之后添加：

```markdown
### 场景 C：文章转小红书卡片图

当用户说"把这篇文章转成图片"、"生成小红书卡片"时：

1. 找到文章文件（用户指定或查找最新）
2. 运行 article_to_images.py 生成卡片图
3. 显示生成的图片路径

\```bash
# 生成卡片图
python3 .agents/skills/video-to-article/scripts/article_to_images.py <article.md>

# 预览拆分方案（不生成图片）
python3 .agents/skills/video-to-article/scripts/article_to_images.py <article.md> --dry-run
\```

图片保存到与文章同目录的 `images/` 子文件夹。
```

- [ ] **Step 2: 在 Triggers 中添加图片相关触发词**

添加：
```
- "把这篇文章转成图片" / "文章转图片" / "生成小红书卡片"
```

- [ ] **Step 3: 在 File Structure 中添加 article_to_images.py**

- [ ] **Step 4: 在 Requirements 中添加 Playwright 依赖**

```markdown
### 可选（文章转图片）
- **playwright** (`pip install playwright && playwright install chromium`)
```

- [ ] **Step 5: 更新 Version 为 3.1.0**

- [ ] **Step 6: Commit**

```bash
git add .agents/skills/video-to-article/SKILL.md
git commit -m "docs: add scene C (article to images) to SKILL.md"
```

---

### Task 4: 更新 README.md 和 CHANGELOG.md

**Files:**
- Modify: `.agents/skills/video-to-article/README.md`
- Modify: `.agents/skills/video-to-article/CHANGELOG.md`

- [ ] **Step 1: 在 README.md 中添加文章转图片的说明**

在"使用示例"部分添加示例 4，在"核心特性"中添加"小红书卡片图"。

- [ ] **Step 2: 在 CHANGELOG.md 中添加 v3.1.0 记录**

- [ ] **Step 3: Commit**

```bash
git add .agents/skills/video-to-article/README.md .agents/skills/video-to-article/CHANGELOG.md
git commit -m "docs: update README and CHANGELOG for v3.1.0 article-to-images"
```

---

### Task 5: 端到端验证

- [ ] **Step 1: 用 `--dry-run` 验证卡片拆分**

Run: `python3 .agents/skills/video-to-article/scripts/article_to_images.py articles/某篇文章.md --dry-run`
Expected: 输出卡片数量和每张卡片的类型、标题预览

- [ ] **Step 2: 实际生成图片**

Run: `python3 .agents/skills/video-to-article/scripts/article_to_images.py articles/某篇文章.md`
Expected: 在 `articles/分类/images/` 下生成多张 PNG 图片

- [ ] **Step 3: 检查图片尺寸**

Run: `python3 -c "from PIL import Image; img=Image.open('articles/分类/images/01-xxx.png'); print(img.size)"`
Expected: `(1080, 1440)`
