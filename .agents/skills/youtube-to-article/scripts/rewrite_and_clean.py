#!/usr/bin/env python3
"""
重写文章为易读版本并自动清理原始文件
"""
import sys
from pathlib import Path


def rewrite_article_cleanup(original_path, keep_original=False):
    """
    重写文章并选择是否保留原始文件

    Args:
        original_path: 原始文章路径
        keep_original: 是否保留原始文件（默认False，删除）

    Returns:
        str: 重写后的文件路径
    """
    original_path = Path(original_path)

    # 生成新文件名
    if '-易读版' in original_path.stem:
        print("⚠️  这已经是易读版文件了")
        return str(original_path)

    if keep_original:
        new_filename = original_path.stem.replace('.md', '') + '-易读版.md'
        new_path = original_path.parent / new_filename
        print(f"📝 将保留原始文件: {original_path.name}")
    else:
        new_filename = original_path.stem.replace('.md', '') + '-易读版.md'
        new_path = original_path.parent / new_filename
        print(f"🗑️  完成后将删除原始文件: {original_path.name}")

    print(f"✅ 易读版将保存为: {new_path.name}")

    # 生成提示
    print()
    print("="*60)
    print("🤖 在 Claude Code 中说：")
    print("="*60)
    print()
    print(f"重写文章 {original_path} 为易读版本")
    print()
    print("说明：")
    print("  - AI将理解内容并重写成通顺的文章")
    print("  - 添加标点符号和分段")
    print("  - 提炼核心观点和总结")
    print()

    if not keep_original:
        print("💡 完成后原始文件会被自动删除")
    else:
        print("💡 原始文件会被保留作为备份")

    return str(new_path)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python rewrite_and_clean.py <文章路径> [--keep-original]")
        print()
        print("示例:")
        print("  python rewrite_and_clean.py articles/技术编程/20260312-xxx.md")
        print("  python rewrite_and_clean.py articles/技术编程/20260312-xxx.md --keep-original")
        sys.exit(1)

    article_path = sys.argv[1]
    keep_original = '--keep-original' in sys.argv

    if not Path(article_path).exists():
        print(f"❌ 文件不存在: {article_path}")
        sys.exit(1)

    rewrite_article_cleanup(article_path, keep_original)
