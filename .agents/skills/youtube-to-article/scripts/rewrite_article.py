#!/usr/bin/env python3
"""
使用 AI 重写文章为易读版本
"""
import sys
from pathlib import Path

def rewrite_article_for_readability(article_path):
    """
    重写文章为易读版本

    Args:
        article_path: 原始文章路径

    Returns:
        str: 重写后的文章路径
    """
    # 读取原始文章
    with open(article_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取转录部分
    import re
    transcript_match = re.search(r'## 📝 详细内容\n\n### 完整转录\n\n以下(.+?)---', content, re.DOTALL)

    if not transcript_match:
        print("❌ 无法找到转录内容")
        return None

    transcript = transcript_match.group(1).strip()

    # 提取视频信息
    video_info = {}
    title_match = re.search(r'# (.+)', content)
    if title_match:
        video_info['title'] = title_match.group(1)

    channel_match = re.search(r'- \*\*频道\*\*[:\s]+(.+)', content)
    if channel_match:
        video_info['channel'] = channel_match.group(1).strip()

    # 生成新的文件名
    article_path = Path(article_path)
    new_filename = article_path.stem.replace('-polished', '') + '-易读版.md'
    new_path = article_path.parent / new_filename

    # 保存重写提示
    prompt_file = article_path.parent / f"{article_path.stem}_rewrite_prompt.txt"
    with open(prompt_file, 'w', encoding='utf-8') as f:
        f.write(f"""# AI 重写文章为易读版本

## 原始文章
{article_path}

## 视频信息
- 标题: {video_info.get('title', '未知')}
- 频道: {video_info.get('channel', '未知')}

## 转录文字（需要重写的部分）

{transcript[:5000]}
...（转录文字较长，已截断）

## 重写要求

请在 Claude Code 中运行以下命令来重写这篇文章：

```
读取文件 {article_path}
理解视频内容，用通俗易懂的语言重新写成一篇结构清晰、有标点符号、分段的易读文章。
保留核心观点，但用更通顺的方式表达，添加适当的总结和可执行建议。
```

## 使用方法

在 Claude Code 中说：
"重写文章 {article_path} 为易读版本"

或者：
"帮我用AI重写 {article_path}，让它更容易阅读"
""")

    print(f"✅ 已生成重写提示文件: {prompt_file}")
    print(f"\n💡 使用方法：")
    print(f"在 Claude Code 中说：\"重写文章 {article_path} 为易读版本\"")

    return new_path


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python rewrite_article.py <文章路径>")
        sys.exit(1)

    article_path = sys.argv[1]

    if not Path(article_path).exists():
        print(f"❌ 文件不存在: {article_path}")
        sys.exit(1)

    result_path = rewrite_article_for_readability(article_path)

    if result_path:
        print(f"\n✅ 准备就绪！")
