#!/usr/bin/env python3
"""
批量润色文章
检测并润色需要AI润色的文章
"""
import sys
import os
import re
from pathlib import Path
from datetime import datetime

# 添加scripts目录到Python路径
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

from opencc import OpenCC

_t2s = OpenCC('t2s')


def convert_to_simplified(text):
    """将繁体中文转换为简体中文"""
    return _t2s.convert(text)


def check_needs_polish(file_path):
    """
    检查文章是否需要润色

    Args:
        file_path: 文章文件路径

    Returns:
        tuple: (是否需要润色, 原因)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 检查：是否有"本文已由 AI 润色"标注
        has_polish_mark = '本文已由 AI 润色' in content or '本文已AI润色' in content

        if has_polish_mark:
            return False, "已润色"

        # 判断需要润色的原因
        reasons = []
        if 'Whisper' in content:
            reasons.append("Whisper转录")
        if '## 详细内容' not in content and '## 📝 详细内容' not in content:
            reasons.append("缺少详细内容")
        if not reasons:
            reasons.append("未标记已润色")

        return True, "; ".join(reasons)

    except Exception as e:
        return False, f"检查失败: {e}"


def list_articles_to_polish(articles_dir="articles"):
    """
    列出需要润色的文章

    Args:
        articles_dir: 文章目录

    Returns:
        list: 需要润色的文章列表
    """
    articles_path = Path(articles_dir)
    needs_polish = []

    for md_file in articles_path.rglob("*.md"):
        needs_polish_flag, reason = check_needs_polish(md_file)
        if needs_polish_flag:
            needs_polish.append({
                'path': md_file,
                'reason': reason
            })

    return needs_polish


def print_article_preview(file_path, lines=30):
    """
    打印文章预览

    Args:
        file_path: 文章路径
        lines: 打印行数
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content_lines = f.readlines()

        print(f"\n{'='*60}")
        print(f"📄 文件: {file_path.name}")
        print(f"{'='*60}")
        print(''.join(content_lines[:lines]))
        if len(content_lines) > lines:
            print(f"\n... (省略 {len(content_lines) - lines} 行)")
    except Exception as e:
        print(f"❌ 读取失败: {e}")


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'help'):
        print("用法: python polish_articles.py <命令> [选项]")
        print("\n命令:")
        print("  list              列出需要润色的文章")
        print("  check <文件>      检查单个文件是否需要润色")
        print("  preview <文件>    预览文章内容（前30行）")
        print("\n示例:")
        print("  python polish_articles.py list")
        print("  python polish_articles.py check articles/202604/16-*.md")
        print("  python polish_articles.py preview articles/202604/16-*.md")
        sys.exit(1)

    command = sys.argv[1]

    if command == 'list':
        print("\n🔍 检查需要润色的文章...\n")
        articles = list_articles_to_polish()

        if not articles:
            print("✅ 所有文章都已润色！")
        else:
            print(f"📋 发现 {len(articles)} 篇文章需要润色：\n")
            for i, article in enumerate(articles, 1):
                rel_path = article['path'].relative_to('articles')
                print(f"{i:2d}. {rel_path}")
                print(f"     原因: {article['reason']}")
            print(f"\n💡 使用 Claude Code 对这些文章执行 AI 润色")

    elif command == 'check':
        if len(sys.argv) < 3:
            print("❌ 请指定要检查的文件")
            sys.exit(1)

        file_pattern = sys.argv[2]
        from glob import glob
        files = glob(file_pattern)

        for file_path in files:
            needs_polish_flag, reason = check_needs_polish(Path(file_path))
            status = "⚠️  需要润色" if needs_polish_flag else "✅ 已润色"
            print(f"{status}: {file_path}")
            if needs_polish_flag:
                print(f"   原因: {reason}")

    elif command == 'preview':
        if len(sys.argv) < 3:
            print("❌ 请指定要预览的文件")
            sys.exit(1)

        file_path = Path(sys.argv[2])
        lines = 30
        if len(sys.argv) > 3 and sys.argv[3].isdigit():
            lines = int(sys.argv[3])

        print_article_preview(file_path, lines)

    else:
        print(f"❌ 未知命令: {command}")
        print("   可用命令: list, check, preview")
        sys.exit(1)
