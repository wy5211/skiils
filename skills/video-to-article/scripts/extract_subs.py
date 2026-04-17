#!/usr/bin/env python3
"""
使用 yt-dlp 提取视频字幕（支持多平台）

支持平台：
- YouTube (youtube.com, youtu.be)
- 哔哩哔哩 (bilibili.com, b23.tv)
- 抖音 (douyin.com, v.douyin.com)
- 以及其他 yt-dlp 支持的平台
"""
import json
import subprocess
import sys
import re
from pathlib import Path


def extract_video_id(url):
    """
    从视频URL中提取视频ID（支持多平台）

    Args:
        url: 视频URL（支持 YouTube、Bilibili、抖音等）

    Returns:
        str: 视频ID，如果无法提取则返回None
    """
    # YouTube URL 格式
    youtube_patterns = [
        r'youtube\.com/watch\?v=([^&]+)',
        r'youtu\.be/([^?]+)',
        r'youtube\.com/embed/([^?]+)',
        r'youtube\.com/v/([^?]+)',
    ]

    # 哔哩哔哩 URL 格式
    bilibili_patterns = [
        r'bilibili\.com/video/([a-zA-Z0-9]+)',
        r'b23\.tv/([a-zA-Z0-9]+)',
        r'bilibili\.com/bangumi/play/([0-9]+)',
    ]

    # 抖音 URL 格式
    douyin_patterns = [
        r'douyin\.com/video/([0-9]+)',
        r'v\.douyin\.com/([a-zA-Z0-9]+)',
    ]

    # 按平台优先级匹配
    all_patterns = [
        ('YouTube', youtube_patterns),
        ('Bilibili', bilibili_patterns),
        ('Douyin', douyin_patterns),
    ]

    for platform, patterns in all_patterns:
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

    # 如果都无法匹配，返回 URL 的哈希值作为 ID
    # 这样可以确保即使无法提取 ID，也能正常工作
    import hashlib
    return hashlib.md5(url.encode()).hexdigest()[:8]


def get_video_info(url, cookies_file=None):
    """
    获取视频元信息

    Args:
        url: YouTube视频URL
        cookies_file: cookies文件路径（可选）

    Returns:
        dict: 视频信息，包含title, channel, duration等
    """
    try:
        cmd = ['yt-dlp', '--dump-json', '--no-playlist', '--no-check-certificates', '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36']
        if cookies_file:
            cmd.extend(['--cookies', cookies_file])
        cmd.append(url)

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        video_info = json.loads(result.stdout)

        return {
            'id': video_info.get('id', ''),
            'title': video_info.get('title', ''),
            'channel': video_info.get('channel', video_info.get('uploader', '')),
            'duration': video_info.get('duration', 0),
            'duration_string': video_info.get('duration_string', ''),
            'upload_date': video_info.get('upload_date', ''),
            'view_count': video_info.get('view_count', 0),
            'description': video_info.get('description', ''),
            'url': url
        }
    except subprocess.CalledProcessError as e:
        print(f"❌ 获取视频信息失败: {e.stderr}")
        return None
    except json.JSONDecodeError:
        print("❌ 解析视频信息失败")
        return None


def extract_subtitles(url, output_dir="/tmp", languages="zh-Hans,zh-Hant,en", cookies_file=None):
    """
    提取视频字幕

    Args:
        url: YouTube视频URL
        output_dir: 输出目录
        languages: 优先语言列表（逗号分隔）
        cookies_file: cookies文件路径（可选）

    Returns:
        dict: 包含vtt文件路径和语言信息
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    video_id = extract_video_id(url)
    if not video_id:
        print("❌ 无法从URL提取视频ID")
        return None

    output_template = str(output_dir / f"video_{video_id}")

    try:
        # 构建yt-dlp命令
        cmd = [
            'yt-dlp',
            '--write-subs',
            '--sub-lang', languages,
            '--skip-download',
            '--sub-format', 'vtt',
            '--no-check-certificates',
            '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            '-o', output_template,
            url
        ]
        if cookies_file:
            cmd.insert(-1, '--cookies')
            cmd.insert(-1, cookies_file)

        print(f"🔄 正在提取字幕...")
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            # 如果有cookies失败，尝试不用cookies
            if 'cookies' in result.stderr.lower() or cookies_file:
                print("⚠️  使用cookies失败，尝试直接提取...")
                cmd = [c for c in cmd if c != '--cookies' and c != cookies_file]
                result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0:
                print(f"❌ 提取字幕失败: {result.stderr}")
                return None

        # 查找生成的VTT文件
        vtt_files = list(output_dir.glob(f"video_{video_id}*.vtt"))

        if not vtt_files:
            print("❌ 未找到字幕文件")
            return None

        # 返回找到的字幕文件
        result = {
            'video_id': video_id,
            'vtt_files': []
        }

        for vtt_file in vtt_files:
            # 从文件名提取语言代码
            lang_match = re.search(rf'video_{video_id}\.([^.]+)\.vtt', vtt_file.name)
            lang_code = lang_match.group(1) if lang_match else 'unknown'

            result['vtt_files'].append({
                'path': str(vtt_file),
                'language': lang_code,
                'filename': vtt_file.name
            })

        print(f"✅ 成功提取 {len(result['vtt_files'])} 个字幕文件")
        for vtt in result['vtt_files']:
            print(f"   - {vtt['language']}: {vtt['filename']}")

        return result

    except Exception as e:
        print(f"❌ 提取字幕时出错: {e}")
        return None


def format_duration(seconds):
    """
    将秒数格式化为时长字符串

    Args:
        seconds: 秒数

    Returns:
        str: 格式化的时长 (HH:MM:SS)
    """
    # 确保转换为整数（处理可能的浮点数）
    seconds = int(seconds)

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python extract_subs.py <YouTube_URL>")
        sys.exit(1)

    url = sys.argv[1]

    print(f"🎬 处理视频: {url}\n")

    # 获取视频信息
    video_info = get_video_info(url)
    if video_info:
        print("📺 视频信息:")
        print(f"   标题: {video_info['title']}")
        print(f"   频道: {video_info['channel']}")
        if video_info['duration']:
            duration = format_duration(video_info['duration'])
            print(f"   时长: {duration}")
        print()

    # 提取字幕
    subs = extract_subtitles(url)
    if subs:
        print(f"\n✅ 完成！字幕文件已保存到 /tmp/")
    else:
        print("\n❌ 字幕提取失败")
        sys.exit(1)
