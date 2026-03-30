#!/usr/bin/env python3
"""
将 Markdown 文章按章节拆分为卡片数据，渲染为小红书风格图片。

用法:
  python3 article_to_images.py <article.md> [options]

Options:
  --output-dir DIR    输出目录（默认与文章同目录的 images/）
  --width PX          卡片宽度（默认 1080）
  --height PX         卡片高度（默认 1440）
  --dry-run           只预览拆分方案，不生成图片
"""
import sys
import re
import argparse
from pathlib import Path


# ── 工具函数 ──────────────────────────────────────────────

def strip_emoji(text):
    """移除常见 emoji 字符，保留中文等正常文字"""
    emoji_pattern = re.compile(
        "["
        # Emoji/符号块（这些范围内不含 CJK 常用字符）
        "\U0001F300-\U0001F5FF"   # Misc Symbols and Pictographs
        "\U0001F600-\U0001F64F"   # Emoticons
        "\U0001F680-\U0001F6FF"   # Transport and Map
        "\U0001F700-\U0001F77F"   # Alchemical Symbols
        "\U0001F780-\U0001F7FF"   # Geometric Shapes Extended
        "\U0001F800-\U0001F8FF"   # Supplemental Arrows-C
        "\U0001F900-\U0001F9FF"   # Supplemental Symbols and Pictographs
        "\U0001FA00-\U0001FA6F"   # Chess Symbols
        "\U0001FA70-\U0001FAFF"   # Symbols and Pictographs Extended-A
        "\U0001FC00-\U0001FCFF"   # Symbols for Legacy Computing
        # Regional Indicators (flags)
        "\U0001F1E0-\U0001F1FF"
        # 常见 emoji 专用字符
        "\u200d"                    # Zero Width Joiner
        "\u20E3"                    # Combining Enclosing Keycap
        "\ufe0f"                    # Variation Selector-16
        "\ufe0e"                    # Variation Selector-15
        "\u3030"                    # Wavy Dash
        "\u23cf\u23e9\u231a"      # Special punctuation
        "]+",
        flags=re.UNICODE,
    )
    return emoji_pattern.sub("", text).strip()


def sanitize_filename(name, max_length=40):
    """清理文件名"""
    name = strip_emoji(name)
    cleaned = re.sub(r'[\\/:*?"<>|]', '', name)
    cleaned = re.sub(r'\s+', '-', cleaned)
    return cleaned[:max_length] if cleaned else "card"


# ── Markdown 解析 ────────────────────────────────────────

def parse_article(article_path):
    """
    解析 Markdown 文章，提取元信息和章节内容。

    Returns:
        dict: {'title': str, 'channel': str, 'cards': [...]}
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
            if current_h2_title:
                cards.append({
                    "type": current_h2_type,
                    "title": strip_emoji(current_h2_title),
                    "content": "\n".join(current_h2_content).strip(),
                })
            raw_title = line[3:].strip()
            current_h2_type = raw_title
            current_h2_title = raw_title
            current_h2_content = []
        elif line.startswith("---"):
            continue
        elif line.startswith("*本文由") or line.startswith("*✨") or line.startswith("*💡"):
            continue
        else:
            current_h2_content.append(line)

    if current_h2_title:
        cards.append({
            "type": current_h2_type,
            "title": strip_emoji(current_h2_title),
            "content": "\n".join(current_h2_content).strip(),
        })

    return {"title": title, "channel": channel, "cards": cards}


# ── 卡片拆分 ──────────────────────────────────────────────

def strip_markdown(text):
    """移除 Markdown 格式标记"""
    # 移除加粗/斜体
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'__(.+?)__', r'\1', text)
    text = re.sub(r'_(.+?)_', r'\1', text)
    return text.strip()


def build_card_list(article_data):
    """
    将解析后的文章数据转换为最终的卡片列表。
    封面卡 + 内容卡 + 尾部卡

    Returns:
        list[dict]: [{'card_type': str, 'title': str, 'body': str, 'tags': list}]
    """
    cards = []
    title = article_data["title"]
    channel = article_data["channel"]
    sections = article_data["cards"]

    for section in sections:
        raw_type = section["type"]
        content = strip_emoji(section["content"])
        sec_title = section["title"]

        if "一句话总结" in raw_type:
            cards.append({
                "card_type": "cover",
                "title": title,
                "body": content,
                "channel": channel,
            })
        elif "核心观点" in raw_type:
            points = re.split(r"\n(?=\d+\.)", content)
            for point in points:
                point = point.strip()
                if point:
                    # 移除序号前缀 "1. "
                    point = re.sub(r'^\d+\.\s*', '', point)
                    point = strip_markdown(point)
                    cards.append({
                        "card_type": "point",
                        "title": "核心观点",
                        "body": point,
                    })
        elif "详细内容" in raw_type:
            subsections = re.split(r"\n(?=### )", content)
            for sub in subsections:
                sub = sub.strip()
                if not sub:
                    continue
                sub_title = ""
                sub_body = sub
                if sub.startswith("### "):
                    parts = sub.split("\n", 1)
                    sub_title = strip_emoji(parts[0][4:].strip())
                    sub_body = parts[1].strip() if len(parts) > 1 else ""
                # 跳过无实际内容的子章节（如"以下是视频的完整转录内容："）
                if sub_body and len(sub_body) > 5:
                    cards.append({
                        "card_type": "content",
                        "title": sub_title or "详细内容",
                        "body": sub_body,
                    })
        elif "关键金句" in raw_type:
            # 匹配 > "xxx" 格式
            quotes = re.findall(r'>\s*"(.+?)"\s*$', content, re.MULTILINE)
            if not quotes:
                # 匹配 > xxx 格式（无引号）
                quotes = re.findall(r'>\s*(.+?)\s*$', content, re.MULTILINE)
            for quote in quotes:
                quote = quote.strip()
                if quote and len(quote) > 3:
                    cards.append({
                        "card_type": "quote",
                        "title": "关键金句",
                        "body": quote,
                    })
        elif "重要概念" in raw_type:
            concepts = re.findall(r"-\s*\*\*(.+?)\*\*[：:]\s*(.+)", content)
            for name, explanation in concepts:
                cards.append({
                    "card_type": "concept",
                    "title": name.strip(),
                    "body": explanation.strip(),
                })
        elif "总结" in raw_type:
            cards.append({
                "card_type": "summary",
                "title": "总结与启示",
                "body": content,
            })
        elif "标签" in raw_type:
            tags = re.findall(r"#(\S+)", content)
            if tags and cards:
                cards[-1]["tags"] = tags

    if not cards or cards[0]["card_type"] != "cover":
        cards.insert(0, {
            "card_type": "cover",
            "title": title,
            "body": "",
            "channel": channel,
        })

    return cards


# ── HTML/CSS 模板 ─────────────────────────────────────────

CARD_CSS = """
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
@page {{ size: {width}px {height}px; margin: 0; }}
body {{
    width: {width}px;
    height: {height}px;
    font-family: -apple-system, "PingFang SC", "Hiragino Sans GB",
                 "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
    background: #ffffff;
    overflow: hidden;
}}
.card {{
    width: {width}px;
    height: {height}px;
    padding: 80px 72px;
    display: flex;
    flex-direction: column;
    position: relative;
}}
.card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 8px;
    background: linear-gradient(90deg, #FF6B6B, #FF8E53);
    border-radius: 0 0 4px 4px;
}}
.card-number {{
    position: absolute;
    bottom: 40px; right: 72px;
    font-size: 26px;
    color: #bbb;
}}
/* 封面卡 */
.section-label {{
    font-size: 22px;
    color: #FF6B6B;
    font-weight: 600;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 16px;
}}
.cover-title {{
    font-size: 50px;
    font-weight: 700;
    line-height: 1.4;
    color: #1a1a1a;
    margin-top: 100px;
    flex: 1;
}}
.cover-body {{
    font-size: 34px;
    line-height: 1.6;
    color: #666;
    margin-top: 48px;
}}
.cover-channel {{
    font-size: 26px;
    color: #aaa;
    margin-top: auto;
}}
/* 内容卡标题 */
.card-title {{
    font-size: 42px;
    font-weight: 700;
    line-height: 1.4;
    color: #1a1a1a;
    margin-bottom: 36px;
}}
/* 正文 */
.card-body {{
    font-size: 30px;
    line-height: 1.85;
    color: #333;
    flex: 1;
    overflow: hidden;
}}
.card-body p {{
    margin-bottom: 22px;
}}
/* 金句卡 */
.quote-mark {{
    font-size: 90px;
    color: #FF6B6B;
    line-height: 0.8;
    margin-bottom: 16px;
    font-family: Georgia, serif;
}}
.quote-body {{
    font-size: 34px;
    line-height: 1.8;
    color: #444;
    font-style: italic;
    flex: 1;
    display: flex;
    align-items: center;
    padding: 0 10px;
}}
/* 概念卡 */
.concept-name {{
    font-size: 38px;
    font-weight: 700;
    color: #FF6B6B;
    margin-bottom: 28px;
}}
/* 标签 */
.tags {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin-top: auto;
}}
.tag {{
    font-size: 22px;
    color: #FF6B6B;
    background: #FFF0F0;
    padding: 8px 22px;
    border-radius: 20px;
}}
"""


def render_card_html(card, index, total, width=1080, height=1440):
    """将单张卡片数据渲染为完整 HTML 页面"""
    css = CARD_CSS.format(width=width, height=height)
    card_type = card["card_type"]

    if card_type == "cover":
        inner = f"""
        <div class="section-label">VIDEO NOTE</div>
        <div class="cover-title">{escape_html(card['title'])}</div>
        <div class="cover-body">{escape_html(card['body'])}</div>
        <div class="cover-channel">{escape_html(card.get('channel', ''))}</div>
        """
    elif card_type == "quote":
        inner = f"""
        <div class="section-label">{escape_html(card['title'])}</div>
        <div class="quote-mark">&ldquo;</div>
        <div class="quote-body">{escape_html(card['body'])}</div>
        """
    elif card_type == "concept":
        inner = f"""
        <div class="section-label">IMPORTANT</div>
        <div class="concept-name">{escape_html(card['title'])}</div>
        <div class="card-body"><p>{escape_html(card['body'])}</p></div>
        """
    else:
        body_html = card["body"].replace("\n\n", "</p><p>").replace("\n", "<br>")
        body_html = f"<p>{body_html}</p>"
        inner = f"""
        <div class="section-label">{escape_html(card['title'])}</div>
        <div class="card-body">{body_html}</div>
        """

    tags_html = ""
    if card.get("tags"):
        tag_items = "".join(
            f'<span class="tag">#{escape_html(t)}</span>' for t in card["tags"]
        )
        tags_html = f'<div class="tags">{tag_items}</div>'

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{css}</style></head>
<body>
<div class="card">
    {inner}
    {tags_html}
    <div class="card-number">{index + 1} / {total}</div>
</div>
</body></html>"""


def escape_html(text):
    """转义 HTML 特殊字符"""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


# ── Playwright 截图 ──────────────────────────────────────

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
            html = render_card_html(card, i, len(cards), width, height)
            safe_name = sanitize_filename(card["title"])
            img_path = output_dir / f"{i+1:02d}-{safe_name}.png"

            page = browser.new_page(viewport={"width": width, "height": height})
            page.set_content(html)
            page.screenshot(path=str(img_path), full_page=False)
            page.close()

            image_paths.append(str(img_path))
            print(f"  [{i+1}/{len(cards)}] {img_path.name}")

        browser.close()

    return image_paths


# ── CLI 入口 ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="将 Markdown 文章转为小红书风格卡片图"
    )
    parser.add_argument("article", help="文章 .md 文件路径")
    parser.add_argument("--output-dir", help="输出目录（默认与文章同目录的 images/）")
    parser.add_argument("--width", type=int, default=1080, help="卡片宽度（默认 1080）")
    parser.add_argument("--height", type=int, default=1440, help="卡片高度（默认 1440）")
    parser.add_argument("--dry-run", action="store_true", help="只预览拆分方案，不生成图片")
    args = parser.parse_args()

    article_path = Path(args.article)
    if not article_path.exists():
        print(f"文件不存在: {article_path}")
        sys.exit(1)

    # 解析文章
    article_data = parse_article(article_path)
    card_list = build_card_list(article_data)

    print(f"标题: {article_data['title']}")
    print(f"频道: {article_data['channel']}")
    print(f"卡片数量: {len(card_list)}")
    print()

    for i, card in enumerate(card_list):
        body_preview = card["body"][:80].replace("\n", " ")
        if len(card["body"]) > 80:
            body_preview += "..."
        tags_info = f" +tags({len(card.get('tags', []))})" if card.get("tags") else ""
        print(f"  [{i+1:02d}] {card['card_type']:8s} | {card['title']}")
        print(f"        {body_preview}{tags_info}")

    if args.dry_run:
        print()
        print("(dry-run 模式，未生成图片)")
        return

    # 生成图片
    output_dir = args.output_dir or str(article_path.parent / "images")
    print()
    print("正在生成卡片图...")

    image_paths = render_cards_to_images(
        card_list, output_dir, args.width, args.height
    )

    if image_paths:
        print()
        print(f"已生成 {len(image_paths)} 张卡片图:")
        for p in image_paths:
            print(f"  {p}")
    else:
        print("未生成图片（Playwright 未安装或出错）")


if __name__ == "__main__":
    main()
