#!/usr/bin/env python3
"""
自动重写文章的辅助脚本
由Claude Code在检测到.rewrite_pending标记时调用
"""
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("❌ 错误：缺少文章路径参数")
        print("用法: python auto_rewrite_article.py <文章路径>")
        sys.exit(1)

    article_path = Path(sys.argv[1])

    if not article_path.exists():
        print(f"❌ 错误：文章文件不存在: {article_path}")
        sys.exit(1)

    print("="*60)
    print("🤖 开始AI重写文章")
    print("="*60)
    print()
    print(f"📄 原始文章: {article_path}")
    print()

    # 读取原始文章
    with open(article_path, 'r', encoding='utf-8') as f:
        original_content = f.read()

    print("📖 已读取原始文章内容")
    print()

    # 提取视频信息（从文章开头）
    lines = original_content.split('\n')
    title = ""
    channel = ""
    transcript_start = -1

    for i, line in enumerate(lines):
        if line.startswith('# '):
            title = line[2:].strip()
        elif '频道' in line and '**:**' in line:
            channel = line.split('**:**')[1].strip()
        elif line.startswith('## 📝 详细内容'):
            transcript_start = i
            break

    print(f"📺 视频: {title}")
    print(f"👤 频道: {channel}")
    print()

    # 提取转录文本部分
    if transcript_start > 0:
        # 查找完整转录部分
        for j in range(transcript_start, len(lines)):
            if '### 完整转录' in lines[j]:
                transcript_start = j + 2  # 跳过"### 完整转录"和空行
                break

        # 提取纯转录文本（去掉后面的章节）
        transcript_lines = []
        for j in range(transcript_start, len(lines)):
            line = lines[j].strip()
            # 遇到下一个章节标题时停止
            if line.startswith('## 📌 总结') or line.startswith('## 🔑 关键金句'):
                break
            if line and not line.startswith('###') and not line.startswith('---'):
                transcript_lines.append(line)

        transcript = '\n'.join(transcript_lines)
    else:
        transcript = ""

    if not transcript:
        print("⚠️  未找到转录文本，无法重写")
        sys.exit(1)

    print("✅ 已提取转录文本")
    print(f"📏 文本长度: {len(transcript)} 字符")
    print()

    # 生成重写提示
    print("="*60)
    print("📝 Claude Code重写指令")
    print("="*60)
    print()
    print("请在Claude Code中执行以下操作：")
    print()
    print(f"1. 读取文章: {article_path}")
    print("2. 理解视频内容和核心观点")
    print("3. 将转录文本重写为易读的结构化文章")
    print("4. 生成包含以下部分的文章：")
    print("   - 📊 一句话总结")
    print("   - 💡 核心观点（3-5个）")
    print("   - 📝 详细内容（分章节，段落清晰）")
    print("   - 🔑 关键金句")
    print("   - 📚 重要概念")
    print("   - 📌 总结与启示")
    print("   - 🏷️ 标签")
    print()
    print("重写要求：")
    print("- 添加标点符号和分段")
    print("- 保持原文观点和准确性")
    print("- 使用清晰的标题层级")
    print("- 提炼关键金句和重要概念")
    print("- 生成有价值的总结")
    print("- 语言流畅，适合阅读")
    print()
    print("完成后：")
    print(f"- 替换原始文件: {article_path}")
    print(f"- 删除标记文件: {article_path.parent}/.rewrite_pending")
    print()


if __name__ == '__main__':
    main()
