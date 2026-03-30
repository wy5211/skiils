#!/usr/bin/env python3
"""
解析VTT格式字幕文件，提取纯文本转录内容
"""
import re
import sys
from pathlib import Path


def parse_vtt(vtt_file):
    """
    解析VTT字幕文件并提取转录文本

    Args:
        vtt_file: VTT文件路径

    Returns:
        str: 清理后的转录文本
    """
    with open(vtt_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    transcript_lines = []

    for line in lines:
        # 跳过VTT头部
        if line.startswith('WEBVTT') or line.strip() == '':
            continue

        # 跳过时间戳行 (例如: 00:00:00.000 --> 00:00:05.000)
        if re.match(r'\d{2}:\d{2}:\d{2}\.\d{3} -->', line):
            continue

        # 跳过样式/配置行
        if line.startswith('NOTE') or line.startswith('STYLE'):
            continue

        # 跳过元数据行 (例如: (作者: xxx))
        if line.strip().startswith('(') and any(keyword in line for keyword in ['作者', '译者', '字幕']):
            continue

        # 处理文本行
        text = line.strip()
        if text and not re.match(r'^\d+$', text):
            # 移除括号内的重复内容 (通常是音效或背景信息)
            text = re.sub(r'\([^)]*\)', '', text).strip()
            # 移除常见的字幕标记
            text = re.sub(r'<[^>]+>', '', text)  # 移除HTML标签
            text = re.sub(r'\{[^}]+\}', '', text)  # 移除花括号内容
            text = re.sub(r'\[[^\]]+\]', '', text)  # 移除方括号内容（通常是音效）

            if text and len(text) > 1:  # 过滤单字符
                transcript_lines.append(text)

    # 将行连接成段落，尝试保持合理的分段
    result = []
    current_paragraph = []

    for line in transcript_lines:
        current_paragraph.append(line)

        # 如果一行以句号、问号或感叹号结尾，可能是段落结束
        if line.rstrip().endswith(('.', '。', '?', '？', '!', '！')):
            result.append(' '.join(current_paragraph))
            current_paragraph = []
        elif len(current_paragraph) >= 5:  # 每5行作为一个段落
            result.append(' '.join(current_paragraph))
            current_paragraph = []

    # 添加剩余内容
    if current_paragraph:
        result.append(' '.join(current_paragraph))

    return '\n\n'.join(result)


def parse_vtt_to_text(vtt_file, output_file=None):
    """
    解析VTT文件并可选地保存到输出文件

    Args:
        vtt_file: VTT文件路径
        output_file: 输出文件路径（可选）

    Returns:
        str: 转录文本
    """
    transcript = parse_vtt(vtt_file)

    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(transcript, encoding='utf-8')
        print(f"✅ 字幕已保存到: {output_file}")

    return transcript


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python parse_vtt.py <vtt文件> [输出文件]")
        sys.exit(1)

    vtt_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    transcript = parse_vtt_to_text(vtt_file, output_file)
    print(f"📊 提取字符数: {len(transcript)}")

    if not output_file:
        print("\n--- 转录文本预览 ---")
        print(transcript[:500] + "..." if len(transcript) > 500 else transcript)
