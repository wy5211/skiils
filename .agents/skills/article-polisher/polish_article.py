#!/usr/bin/env python3
"""
文章润色脚本 - 将生硬的转录文字转换为易读文章
"""
import sys
import os
import re
from pathlib import Path
from datetime import datetime


def find_latest_article(base_dir="articles"):
    """查找最新的文章文件"""
    articles_dir = Path(base_dir)
    if not articles_dir.exists():
        return None

    # 递归查找所有md文件
    md_files = list(articles_dir.rglob("*.md"))
    if not md_files:
        return None

    # 按修改时间排序，返回最新的
    latest = max(md_files, key=lambda f: f.stat().st_mtime)
    return latest


def extract_transcript_from_file(file_path):
    """
    从文章文件中提取"完整转录"部分

    Returns:
        tuple: (title, transcript, metadata) 或 (None, None, None)
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取标题
    title_match = re.search(r'^# (.+)', content, re.MULTILINE)
    title = title_match.group(1) if title_match else Path(file_path).stem

    # 提取元信息
    metadata = {}
    channel_match = re.search(r'-?\*\s*频道\*:\s*(.+)', content)
    if channel_match:
        metadata['channel'] = channel_match.group(1).strip()

    # 提取转录内容
    # 查找"### 完整转录"部分
    transcript_section = re.search(
        r'###\s*完整转录\s*\n\s*以下是视频的完整转录内容：\s*\n(.+?)\s*---',
        content,
        re.DOTALL
    )

    if transcript_section:
        transcript = transcript_section.group(1).strip()
    else:
        # 如果没有找到专门的转录部分，尝试提取主要内容
        transcript = content

    return title, transcript, metadata


def polish_article_with_ai(transcript, video_info, output_path):
    """
    准备AI润色的prompt

    Args:
        transcript: 转录文本
        video_info: 视频信息
        output_path: 输出文件路径
    """
    # 这里应该调用Claude API
    # 由于我们在Claude Code环境中，直接返回提示内容
    prompt = f"""你是一个专业的内容编辑，擅长将视频转录文字转换为高质量的可读文章。

## 任务
请将以下YouTube视频转录文字，转换为一篇通顺易读的中文文章。

## 视频信息
- 标题: {video_info.get('title', '未知')}
- 频道: {video_info.get('channel', '未知')}

## 转录文字（原始内容）
```
{transcript[:5000]}...
```
（注：文字可能超长，已截断，实际使用完整内容）

## 要求

### 内容处理
1. **语言润色**：将口语化的转录转换为书面语
2. **逻辑重组**：整理内容逻辑，划分清晰的段落
3. **信息提取**：保留核心信息和数据
4. **去除冗余**：删除重复、无意义的表达

### 文章结构

```markdown
# [视频标题]

**📺 视频信息**
- **频道**: [频道名称]
- **时长**: [时长]

---

## 📊 一句话总结

[用1-2句话概括视频核心主题]

---

## 💡 核心观点

1. **[观点1标题]**: [详细解释，包含例子或数据]
2. **[观点2标题]**: [详细解释]
3. **[观点3标题]**: [详细解释]

---

## 📝 详细内容

### [章节1]

[润色后的内容，语言通顺，每段2-4句话]

### [章节2]

[继续...]

---

## 🔑 关键金句

> "[提炼出的精辟语句]"

---

## 📚 重要概念

- **[概念]**: [简明解释]

---

## 📌 总结与启示

[总结视频的核心价值，给出可执行的启示]

---

## 🏷️ 标签
#标签1 #标签2
```

### 注意事项
- 不要添加视频中没有的信息
- 保持客观，不夸大其词
- 数据和事实要准确
- 使用简洁明了的语言
"""

    return prompt


def save_polished_article(output_path, polished_content):
    """保存润色后的文章"""
    # 确保目录存在
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 保存到新文件（添加 polished 标记）
    polished_path = output_path.parent / f"{output_path.stem}-polished.md"

    with open(polished_path, 'w', encoding='utf-8') as f:
        f.write(polished_content)

    return polished_path


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python polish_article.py <文章文件路径>")
        print("  python polish_article.py --latest")
        print("  python polish_article.py --dir <目录路径>")
        print("\n建议：")
        print("  将此脚本的输出作为提示，复制到 Claude 中执行")
        return

    arg = sys.argv[1]

    if arg == "--latest":
        # 查找最新文章
        file_path = find_latest_article()
        if not file_path:
            print("❌ 未找到文章文件")
            return
        print(f"✅ 找到最新文章: {file_path}")

    elif arg == "--dir":
        # 指定目录
        if len(sys.argv) < 3:
            print("❌ 请指定目录路径")
            return
        dir_path = Path(sys.argv[2])
        md_files = list(dir_path.rglob("*.md"))
        if not md_files:
            print(f"❌ 在 {dir_path} 中未找到文章文件")
            return
        file_path = max(md_files, key=lambda f: f.stat().st_mtime)
        print(f"✅ 找到目录中最新文章: {file_path}")

    else:
        file_path = Path(arg)
        if not file_path.exists():
            print(f"❌ 文件不存在: {file_path}")
            return

    # 提取转录
    title, transcript, metadata = extract_transcript_from_file(file_path)

    if not transcript:
        print("❌ 无法提取转录内容")
        return

    print(f"📄 标题: {title}")
    print(f"📝 转录字符数: {len(transcript)}")
    print(f"📺 频道: {metadata.get('channel', '未知')}")

    # 生成AI提示
    print("\n" + "="*60)
    print("📝 AI润色提示已生成")
    print("="*60)
    print("\n💡 使用方法：")
    print("1. 复制以下提示内容")
    print("2. 在 Claude 中执行")
    print("3. Claude 会重新整理文章")
    print("\n" + "="*60)
    print("提示内容：")
    print("="*60 + "\n")

    prompt = polish_article_with_ai(transcript, metadata, file_path)

    # 只显示prompt的前3000个字符，避免太长
    if len(prompt) > 3000:
        display_prompt = prompt[:3000] + "\n\n... (提示内容已截断，完整提示请查看完整输出)"
    else:
        display_prompt = prompt

    print(display_prompt)

    print("\n" + "="*60)
    print("💡 提示")
    print("="*60)
    print("你可以：")
    print("1. 复制上面的提示")
    print("2. 在 Claude 对话框中粘贴")
    print("3. Claude 会根据提示重新整理文章")
    print("4. 将生成的文章保存回文件")
    print("\n或者直接说：")
    print(f"\"请帮我润色这篇文章: {file_path}\"")
    print("我会自动提取转录内容并重新整理成易读的文章。")


if __name__ == '__main__':
    main()
