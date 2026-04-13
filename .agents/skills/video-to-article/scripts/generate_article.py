#!/usr/bin/env python3
"""
YouTube视频转文章 - 智能主脚本
自动检测字幕，优先使用字幕方案，无字幕时自动切换到 Whisper 转录
"""
import sys
import os
import json
import subprocess
import re
from opencc import OpenCC
from pathlib import Path
from datetime import datetime


def load_claude_code_config():
    """
    从 Claude Code 的 settings.json 加载配置

    Returns:
        dict: 配置字典，如果加载失败返回 None
    """
    try:
        config_path = Path.home() / '.claude' / 'settings.json'
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # 从 env 部分提取环境变量
                env_vars = config.get('env', {})

                # 映射环境变量名称
                env_mapping = {
                    'ANTHROPIC_AUTH_TOKEN': 'ANTHROPIC_API_KEY',
                    'ANTHROPIC_BASE_URL': 'ANTHROPIC_BASE_URL'
                }

                # 设置环境变量
                for old_key, new_key in env_mapping.items():
                    if old_key in env_vars:
                        os.environ[new_key] = env_vars[old_key]
                        print(f"✅ 已加载 Claude Code 配置: {new_key}")

                return env_vars
    except Exception as e:
        print(f"⚠️  无法加载 Claude Code 配置: {e}")
        return None
    return None


# 启动时加载配置
load_claude_code_config()

_t2s = OpenCC('t2s')
from pathlib import Path
from datetime import datetime

# 添加scripts目录到Python路径
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

from extract_subs import get_video_info, extract_subtitles, extract_video_id, format_duration
from parse_vtt import parse_vtt
from categorize import categorize_video, create_category_directories
from update_index import add_to_index


# 繁简体映射表（常用字）


def convert_to_simplified(text):
    """将繁体中文转换为简体中文"""
    return _t2s.convert(text)


def sanitize_filename(title, max_length=80):
    """
    清理和格式化文件名

    Args:
        title: 原始标题
        max_length: 最大长度

    Returns:
        str: 清理后的简体中文标题
    """
    # 转换为简体中文
    title = convert_to_simplified(title)

    # 移除或替换不适合文件名的字符
    cleaned = []
    for c in title:
        if c.isalnum() or c in (' ', '-', '_'):
            cleaned.append(c)
        elif c in ('【', '】', '(', ')', '（', '）', '「', '」', '『', '』'):
            cleaned.append('_')
        elif c in ('，', '。', '、', '：', '；', '！', '？', '…'):
            cleaned.append('_')
        # 其他符号直接跳过

    title = ''.join(cleaned)

    # 移除多余的下划线和空格
    title = re.sub(r'[-_\s]+', '-', title)
    title = title.strip('-_')

    # 限制长度
    if len(title) > max_length:
        title = title[:max_length].rsplit('-', 1)[0]

    return title if title else 'untitled'


def format_transcript_paragraphs(text, sentences_per_paragraph=5):
    """
    将连续的转录文本分段，提高可读性

    Args:
        text: 转录文本
        sentences_per_paragraph: 每个段落的句子数（默认5句）

    Returns:
        str: 分段后的文本
    """
    # 定义句子结束符
    sentence_endings = ('。', '！', '？', '.', '!', '?', '…', '...')

    # 分割成句子
    sentences = []
    current_sentence = []

    for char in text:
        current_sentence.append(char)
        if char in sentence_endings:
            sentence = ''.join(current_sentence).strip()
            if sentence:
                sentences.append(sentence)
            current_sentence = []

    # 添加最后一个未结束的句子
    if current_sentence:
        sentence = ''.join(current_sentence).strip()
        if sentence:
            sentences.append(sentence)

    # 按指定句数组合成段落
    paragraphs = []
    for i in range(0, len(sentences), sentences_per_paragraph):
        paragraph_sentences = sentences[i:i + sentences_per_paragraph]
        paragraph = '  '.join(paragraph_sentences)  # 用两个空格连接句子
        paragraphs.append(paragraph)

    return '\n\n'.join(paragraphs)


def check_subtitles_available(url, cookies_file=None):
    """
    检查视频是否有可用字幕

    Args:
        url: YouTube视频URL
        cookies_file: cookies文件路径（可选）

    Returns:
        tuple: (是否有字幕, 字幕数据)
    """
    try:
        subs_data = extract_subtitles(url, cookies_file=cookies_file)
        if subs_data and subs_data.get('vtt_files'):
            return True, subs_data
        return False, None
    except Exception as e:
        print(f"⚠️  字幕检查出错: {e}")
        return False, None


def download_audio(url, output_dir="/tmp", cookies_file=None):
    """下载视频音频"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    video_id = extract_video_id(url)
    audio_file = output_dir / f"{video_id}.m4a"
    video_file = output_dir / f"{video_id}.mp4"

    try:
        # 首先尝试下载音频
        cmd = ['yt-dlp', '-f', 'bestaudio/best', '-o', str(audio_file), '--no-check-certificates', '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36']
        if cookies_file:
            cmd.extend(['--cookies', cookies_file])
        cmd.append(url)

        print("📥 下载音频...")
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0 and audio_file.exists():
            print(f"✅ 音频已下载")
            return str(audio_file)

        # 如果音频下载失败，尝试下载视频然后提取音频
        print("⚠️  音频下载失败，尝试下载视频...")
        video_file.unlink(missing_ok=True)
        cmd = ['yt-dlp', '-f', '18', '--extractor-args', 'youtube:player_client=android',
               '-o', str(video_file), url]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0 or not video_file.exists():
            return None

        # 使用 ffmpeg 从视频提取音频
        print("🎛️  提取音频...")
        cmd = ['ffmpeg', '-i', str(video_file), '-vn', '-acodec', 'aac', '-b:a', '128k',
               '-y', str(audio_file)]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0 and audio_file.exists():
            # 清理视频文件
            video_file.unlink(missing_ok=True)
            print(f"✅ 音频已提取")
            return str(audio_file)

        return None

    except Exception as e:
        print(f"❌ 音频下载失败: {e}")
        return None


def transcribe_with_whisper(audio_file, model_size="base"):
    """
    使用 Whisper 转录音频

    Args:
        audio_file: 音频文件路径
        model_size: 模型大小 (tiny, base, small, medium, large)

    Returns:
        tuple: (转录文本, segments) 或 (None, None)
    """
    try:
        import whisper

        print(f"🤖 加载 Whisper 模型 ({model_size})...")
        model = whisper.load_model(model_size)

        print("🎙️ 正在转录音频...")
        print("⏳ 这可能需要几分钟，请耐心等待...")

        result = model.transcribe(
            audio_file,
            language='zh',
            task='transcribe',
            verbose=False
        )

        transcript = result['text'].strip()
        segments = result.get('segments', [])

        print(f"✅ Whisper 转录完成: {len(transcript)} 字符")

        return transcript, segments

    except ImportError:
        print("❌ Whisper 未安装")
        print("请运行: pip install openai-whisper")
        return None, None
    except Exception as e:
        print(f"❌ Whisper 转录失败: {e}")
        return None, None


def organize_transcript(transcript, video_title, video_channel):
    """
    自动排版转录文本，提取结构和关键信息

    Args:
        transcript: 原始转录文本
        video_title: 视频标题
        video_channel: 频道名称

    Returns:
        dict: 包含排版后的各部分内容
    """
    print("🔄 正在自动排版...")

    # 分段处理转录文本
    paragraphs = format_transcript_paragraphs(transcript, sentences_per_paragraph=5)

    # 提取核心观点（基于关键词和段落结构）
    key_points = extract_key_points(transcript)

    # 提取关键金句（基于标点和长度）
    key_quotes = extract_key_quotes(transcript)

    # 生成一句话总结
    summary = generate_summary(transcript, video_title)

    # 提取重要概念
    concepts = extract_concepts(transcript)

    return {
        'summary': summary,
        'key_points': key_points,
        'formatted_content': paragraphs,
        'key_quotes': key_quotes,
        'concepts': concepts
    }


def extract_key_points(transcript):
    """从转录文本中提取核心观点"""
    # 简单的基于规则的观点提取
    # 将文本分段，选择包含关键信号的段落
    points = []

    # 寻找包含观点信号的句子
    signals = ['首先', '其次', '然后', '最后', '关键', '重要', '核心',
               '因为', '所以', '因此', '总的来说', '实际上', '事实上']

    sentences = transcript.split('。')
    for sentence in sentences[:20]:  # 只处理前20个句子
        sentence = sentence.strip()
        if len(sentence) > 10 and any(signal in sentence for signal in signals):
            points.append(sentence + '。')
        if len(points) >= 5:
            break

    # 如果没有找到足够的观点，使用长句
    if len(points) < 3:
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 30 and sentence not in points:
                points.append(sentence + '。')
            if len(points) >= 5:
                break

    return points[:5] if points else ["（需要从内容中手动提取核心观点）"]


def extract_key_quotes(transcript):
    """提取关键金句"""
    quotes = []

    # 寻找有引号的内容
    import re
    quoted = re.findall(r'["「」『』]([^"」』』]{10,50})["」』』]', transcript)
    quotes.extend(quoted[:3])

    # 如果引号不够，寻找包含哲理/总结性语言的句子
    if len(quotes) < 3:
        quote_signals = ['这就是', '真正', '只有', '必须', '不能', '最重要的']
        sentences = transcript.split('。')
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 15 and len(sentence) < 50:
                if any(signal in sentence for signal in quote_signals):
                    quotes.append(sentence)
            if len(quotes) >= 5:
                break

    return quotes[:5] if quotes else ["（需要从内容中手动提取关键金句）"]


def generate_summary(transcript, title):
    """生成一句话总结"""
    # 取前200字符作为基础，然后精简
    text = transcript[:200].strip()
    if '。' in text:
        # 找到第一个句号
        first_period = text.index('。')
        return text[:first_period + 1]
    return text[:50] + "..."


def extract_concepts(transcript):
    """提取重要概念"""
    concepts = []

    # 寻找定义或解释性内容
    concept_signals = ['是指', '就是', '意味着', '所谓的', '什么是']

    sentences = transcript.split('。')
    for sentence in sentences[:30]:
        sentence = sentence.strip()
        if len(sentence) > 10 and len(sentence) < 100:
            if any(signal in sentence for signal in concept_signals):
                # 尝试提取概念
                for signal in concept_signals:
                    if signal in sentence:
                        parts = sentence.split(signal)
                        if len(parts) >= 2:
                            concept_name = parts[0].strip()[-10:]  # 取前面的词作为概念名
                            if len(concept_name) > 2:
                                concepts.append({
                                    'name': concept_name,
                                    'explanation': sentence
                                })
                                break
        if len(concepts) >= 3:
            break

    return concepts[:3] if concepts else [{'name': '核心概念', 'explanation': '（需要从内容中手动提取重要概念）'}]


def check_needs_ai_rewrite(transcript, method_used=""):
    """
    检查转录文本是否需要AI重写

    Args:
        transcript: 转录文本
        method_used: 转录方式（Whisper/字幕）

    Returns:
        bool: True表示需要AI重写
    """
    # 所有文章都需要 AI 润色，无论转录方式和标点符号多少
    return True


def analyze_viewpoints(video_title, video_channel, key_points, transcript):
    """
    对文章观点进行客观中立的分析

    Args:
        video_title: 视频标题
        video_channel: 频道名称
        key_points: 核心观点列表
        transcript: 转录文本

    Returns:
        str: 观点分析内容（简体中文）
    """
    try:
        import anthropic

        # 准备核心观点文本
        key_points_text = "\n".join([f"{i+1}. {p}" for i, p in enumerate(key_points)])

        # 准备转录摘要（前2000字）
        transcript_summary = transcript[:2000] if len(transcript) > 2000 else transcript

        # 构建分析 prompt
        prompt = f"""你是一位批判性思维分析师，需要对以下视频文章的观点进行深度分析，帮助读者进行独立思考和判断。

视频标题：{video_title}
频道：{video_channel}

核心观点：
{key_points_text}

转录摘要（前2000字）：
{transcript_summary}

请按以下格式进行分析，保持批判性和客观性：

### 观点概述
[1-2句话总结文章主要讨论的领域和核心论点]

### 正面论证
- 核心论点有哪些合理之处
- 支持证据的强度和可信度如何
- 论证链条的完整性

### 反面论证
- 核心论点可能存在什么漏洞
- 被忽略的反例和反驳证据
- 逻辑谬误识别（如以偏概全、因果混淆、幸存者偏差等）
- 前提假设的质疑
- 如果反对者会怎么反驳

### 适用边界
- 这个观点在什么情况下适用
- 在什么情况下不适用
- 需要/不适用于什么样的人群或情境
- 有哪些限制条件和前提
- 盲目应用可能带来的风险

### 认知偏差检查
- **确认偏差**：是否只关注支持自己观点的证据
- **幸存者偏差**：成功案例是否有代表性
- **可得性偏差**：是否被近期或显著案例影响判断
- **框架效应**：表述方式如何影响理解
- **作者立场**：可能的偏见、立场或利益冲突

### 值得深思的问题
提出3-5个引导深度思考的问题：
- 这个观点颠覆了什么常识认知
- 这个观点在什么情况下会不成立
- 有哪些替代解释可能被忽略
- 个人经历中有支持或反驳的例子吗
- 这个观点的长期影响是什么

### 延伸思考方向
- **理论层面**：可以对比哪些其他理论或观点
- **实践层面**：如何验证或应用到实际情况
- **知识补充**：想深入了解可以看什么
- **讨论话题**：最有争议的部分是什么，适合在什么场合讨论

分析要求：
- 保持批判性思维，不盲目认同也不完全否定
- 指出优点和不足，提供反向观点
- 帮助读者建立独立思考框架
- 每部分简洁明了，3-5句话
"""

        # 调用 Claude API
        # 从环境变量读取配置
        api_key = os.environ.get('ANTHROPIC_API_KEY')
        base_url = os.environ.get('ANTHROPIC_BASE_URL')

        # 如果有自定义 base_url，使用自定义配置
        if base_url and api_key:
            # 注意：智谱 API 使用 glm-4.7 模型
            client = anthropic.Anthropic(api_key=api_key, base_url=base_url)
            model_name = os.environ.get('ANTHROPIC_DEFAULT_SONNET_MODEL', 'glm-4.7')
        else:
            client = anthropic.Anthropic()
            model_name = "claude-sonnet-4-20250514"

        message = client.messages.create(
            model=model_name,
            max_tokens=2000,
            temperature=0.7,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        # 提取响应内容
        analysis_content = message.content[0].text

        # 转换为简体中文
        return convert_to_simplified(analysis_content)

    except ImportError:
        print("⚠️  未安装 anthropic 库，跳过观点分析")
        return get_default_analysis()
    except Exception as e:
        print(f"⚠️  观点分析失败: {e}")
        return get_default_analysis()


def get_default_analysis():
    """
    返回默认的分析内容（当分析失败时使用）

    Returns:
        str: 默认分析文本
    """
    return """### 观点概述
本文观点主要围绕相关领域展开，具体内容请查看文章正文。

### 正面论证
- **核心论点的合理之处**：观点基于一定的事实或逻辑推演
- **支持证据**：可能包含了一些案例或数据支撑

### 反面论证
- **潜在漏洞**：论证可能存在不够严谨的地方
- **逻辑谬误风险**：需要注意以偏概全、因果混淆等问题
- **前提假设**：某些前提可能需要进一步验证

### 适用边界
- **适用范围**：观点可能在特定情境下成立
- **限制条件**：应用时需要考虑个人情况和环境因素
- **风险提示**：盲目应用可能导致不当结论

### 认知偏差检查
- **确认偏差**：是否只关注支持自己观点的证据
- **幸存者偏差**：成功案例是否有代表性
- **可得性偏差**：是否被近期或显著案例影响判断
- **框架效应**：表述方式可能影响理解

### 值得深思的问题
- 这个观点在什么情况下会不成立？
- 有哪些替代解释可能被忽略？
- 这个观点的长期影响是什么？

### 延伸思考方向
- 可以对比哪些其他理论或观点
- 如何在实际生活中验证或应用
- 想深入了解可以阅读哪些相关材料

### 分析说明
由于未安装 AI 分析库或分析失败，以上为默认模板。建议安装 anthropic 库并配置 API Key 以获得深度批判性分析。"""


def generate_article(
    video_url,
    output_dir="articles",
    display=True,
    whisper_model="base",
    force_whisper=False,
    auto_format=True,
    ai_rewrite=False,
    cookies_file=None
):
    """
    将视频转换为结构化文章（智能选择方案）

    Args:
        video_url: 视频URL（支持 YouTube、Bilibili、抖音等）
        output_dir: 输出目录
        display: 是否在终端显示文章内容
        whisper_model: Whisper 模型大小
        force_whisper: 强制使用 Whisper（即使有字幕）
        auto_format: 是否自动排版转录内容（默认：True）
        ai_rewrite: 是否提示使用AI重写为易读版本（默认：False）

    Returns:
        str: 生成的文章文件路径，失败返回None
    """
    print("\n" + "="*60)
    print("🎬 视频转文章")
    print("="*60 + "\n")

    # 步骤1: 获取视频信息
    print("[████░░░░░░░░░░░░░░░] 20% - 获取视频信息...")
    video_info = get_video_info(video_url, cookies_file=cookies_file)
    if not video_info:
        print("❌ 无法获取视频信息")
        return None

    video_id = video_info['id']
    print(f"✅ 视频标题: {video_info['title']}")
    print(f"✅ 频道: {video_info['channel']}")
    if video_info['duration']:
        print(f"✅ 时长: {format_duration(video_info['duration'])}")
    print()

    # 步骤2: 检查字幕或使用 Whisper
    transcript = None
    transcript_method = ""
    audio_file = None

    if force_whisper:
        print("[████████░░░░░░░░░░] 40% - 强制使用 Whisper...")
        transcript_method = "Whisper AI (强制模式)"
    else:
        print("[████████░░░░░░░░░░] 40% - 检查字幕...")
        has_subs, subs_data = check_subtitles_available(video_url, cookies_file=cookies_file)

        if has_subs:
            # 方案A: 使用字幕
            print("✅ 检测到字幕，使用字幕提取方案\n")

            # 选择最佳字幕
            best_vtt = None
            lang_priority = ['zh-Hans', 'zh-Hant', 'zh', 'en']

            for lang in lang_priority:
                for vtt in subs_data['vtt_files']:
                    if vtt['language'].startswith(lang):
                        best_vtt = vtt
                        break
                if best_vtt:
                    break

            if not best_vtt:
                best_vtt = subs_data['vtt_files'][0]

            print(f"[████████████░░░░░░] 60% - 解析字幕 ({best_vtt['language']})...")
            transcript = parse_vtt(best_vtt['path'])
            transcript_method = f"YouTube字幕 ({best_vtt['language']})"
            print(f"✅ 字幕解析完成: {len(transcript)} 字符\n")

        else:
            # 方案B: 使用 Whisper
            print("⚠️  未检测到字幕")
            print("🔄 自动切换到 Whisper 转录方案\n")
            transcript_method = "Whisper AI (自动模式)"

    # 如果需要使用 Whisper
    if not transcript:
        print("[████████████░░░░░░] 60% - Whisper 转录中...")

        audio_file = download_audio(video_url, cookies_file=cookies_file)
        if not audio_file:
            print("❌ 音频下载失败，无法继续")
            return None

        transcript, segments = transcribe_with_whisper(audio_file, whisper_model)

        if not transcript:
            print("❌ 转录失败")
            return None

        print()

        # 清理音频文件
        try:
            os.remove(audio_file)
            print("🗑️  已清理临时音频文件\n")
        except:
            pass

    # 步骤3: 分类（用于索引标签，不再用于目录）
    print("[████████████████░░] 80% - 自动分类...")
    category = categorize_video(video_info)
    print(f"✅ 分类: {category}\n")

    # 按当前月份创建目录
    date_folder = datetime.now().strftime("%Y%m")
    date_dir = Path(output_dir) / date_folder
    date_dir.mkdir(parents=True, exist_ok=True)

    # 计算序号：查找目录中已有文件的最大序号
    existing_files = sorted(date_dir.glob("*.md"))
    next_num = 1
    if existing_files:
        for f in existing_files:
            match = re.match(r'^(\d+)-', f.name)
            if match:
                next_num = max(next_num, int(match.group(1)) + 1)
    seq = f"{next_num:02d}"

    # 步骤4: 自动排版（如果启用）
    organized_content = None
    if auto_format:
        print("[████████████████░░░] 90% - 自动排版...")
        organized_content = organize_transcript(
            transcript,
            video_info['title'],
            video_info['channel']
        )
        transcript_method += " + 自动排版"

    # 步骤4.5: 观点分析
    print("[████████████████░░░] 95% - 观点分析中...")
    key_points_for_analysis = organized_content['key_points'] if organized_content else ["（核心观点）"]
    analysis = analyze_viewpoints(
        video_info['title'],
        video_info['channel'],
        key_points_for_analysis,
        transcript
    )

    # 步骤5: 生成文章
    print("[████████████████████] 100% - 生成文章...")

    # 生成文件名：序号-视频发布日期-简体标题.md
    video_upload_date = video_info.get('upload_date', '')
    if video_upload_date and len(video_upload_date) >= 8:
        date_str = video_upload_date[:8]
    else:
        date_str = datetime.now().strftime("%Y%m%d")

    safe_title = sanitize_filename(video_info['title'], max_length=80)

    filename = f"{seq}-{date_str}-{safe_title}.md"

    file_path = date_dir / filename

    # 生成文章内容
    if auto_format and organized_content:
        # 使用自动排版后的内容
        summary = convert_to_simplified(organized_content['summary'])
        key_points = [convert_to_simplified(p) for p in organized_content['key_points']]
        formatted_transcript = convert_to_simplified(organized_content['formatted_content'])
        key_quotes = [convert_to_simplified(q) for q in organized_content['key_quotes']]
        concepts = [{'name': convert_to_simplified(c['name']), 'explanation': convert_to_simplified(c['explanation'])} for c in organized_content['concepts']]

        # 格式化核心观点
        points_text = "\n".join([f"{i+1}. **{p}**" for i, p in enumerate(key_points)])

        # 格式化金句
        quotes_text = "\n".join([f'> "{q}"' for q in key_quotes])

        # 格式化概念
        concepts_text = "\n".join([f"- **{c['name']}**: {c['explanation'][:100]}..." for c in concepts])

        format_note = "\n\n*本文已自动排版，转录内容经过初步结构化处理。如需进一步润色为易读文章，Claude Code 将自动执行 AI 润色。*"
    else:
        # 使用原始转录
        formatted_transcript = format_transcript_paragraphs(transcript, sentences_per_paragraph=5)
        summary = "（视频核心主题概括）"
        points_text = "- （核心观点1）\n- （核心观点2）\n- （核心观点3）"
        quotes_text = '> （从转录内容中提取的关键金句）'
        concepts_text = "- **概念**: 解释"
        format_note = "\n\n*提示：运行时添加 --no-format 参数可跳过自动排版，生成原始转录文本。*\n"

    # 格式化视频发布日期（从 YYYYMMDD 转换为 YYYY-MM-DD）
    upload_date_raw = video_info.get('upload_date', '')
    if upload_date_raw and len(upload_date_raw) >= 8:
        try:
            upload_date_formatted = f"{upload_date_raw[:4]}-{upload_date_raw[4:6]}-{upload_date_raw[6:8]}"
        except:
            upload_date_formatted = upload_date_raw
    else:
        upload_date_formatted = '未知'

    # 转换标题和频道为简体中文
    title_simplified = convert_to_simplified(video_info['title'])
    channel_simplified = convert_to_simplified(video_info['channel'])

    article_content = f"""# {title_simplified}

**📺 视频信息**
- **频道**: {channel_simplified}
- **时长**: {format_duration(video_info['duration']) if video_info['duration'] else '未知'}
- **发布日期**: {upload_date_formatted}
- **视频URL**: {video_url}
- **文章生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
- **转录方式**: {transcript_method}

---

## 📊 一句话总结

{summary}

---

## 💡 核心观点

{points_text}

---

## 📝 详细内容

### 完整转录

以下是视频的完整转录内容：

{formatted_transcript}

---

## 🔑 关键金句

{quotes_text}

---

## 📚 重要概念

{concepts_text}

---

## 📌 总结与启示

（基于内容的总结）

---

## 🏷️ 标签

#{category.replace(' ', '')} #视频总结 #YouTube文章

---

## 🤖 大模型观点分析

{analysis}

---

*本文由视频转文章技能自动生成*{format_note}
"""

    # 保存文章
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(article_content)

    # 更新索引
    tags = [category.replace(' ', '')]
    if "Whisper" in transcript_method:
        tags.append("Whisper转录")

    add_to_index({
        "title": video_info['title'],
        "video_id": video_id,
        "channel": video_info['channel'],
        "category": category,
        "file_path": str(file_path.relative_to(output_dir)),
        "tags": tags
    })

    print(f"\n✅ 文章已保存: {file_path}")
    print(f"📝 转录方式: {transcript_method}")
    print()

    # 检查是否需要AI润色
    needs_rewrite = check_needs_ai_rewrite(transcript, transcript_method)

    if needs_rewrite or ai_rewrite:
        print("="*60)
        print("NEEDS_AI_POLISH")
        print("="*60)
        print(f"ARTICLE_PATH: {file_path}")
        print("REASON: 所有文章都需要AI润色为易读文章")
        print("="*60)
        print()
        print("Claude Code 请执行 AI 润色步骤：")
        print(f"1. 读取文章: {file_path}")
        print("2. 提取转录文本和视频信息")
        print("3. 按照润色要求重写为通顺易读的文章")
        print("4. 替换原文件内容")
        print()

    # 显示文章内容
    if display:
        print("="*60)
        print("📄 文章内容（前100行）")
        print("="*60)
        lines = article_content.split('\n')
        if len(lines) > 100:
            print('\n'.join(lines[:100]))
            print(f"\n... (省略 {len(lines)-100} 行，完整内容请查看文件)")
        else:
            print(article_content)

    return str(file_path)


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'help'):
        print("用法: python generate_article.py <视频URL> [输出目录] [选项]")
        print("\n选项:")
        print("  --whisper          强制使用 Whisper 转录")
        print("  --model SIZE       Whisper 模型大小 (tiny/base/small/medium/large)")
        print("  --no-format        跳过自动排版（默认启用自动排版）")
        print("  --no-polish        (已废弃，请使用 --no-format)")
        print("  --ai-rewrite       强制标记需要AI润色")
        print("\n示例:")
        print("  # 自动检测并生成文章（默认）")
        print("  python generate_article.py https://www.youtube.com/watch?v=xxx")
        print()
        print("  # 哔哩哔哩视频")
        print("  python generate_article.py https://www.bilibili.com/video/BV1xx")
        print()
        print("  # 强制使用 Whisper")
        print("  python generate_article.py <URL> --whisper")
        print()
        print("  # 使用更大的 Whisper 模型（更准确但更慢）")
        print("  python generate_article.py <URL> --whisper --model small")
        print()
        print("  # 生成后标记需要AI润色")
        print("  python generate_article.py <URL> --ai-rewrite")
        print()
        print("  # 生成原始转录（不进行自动排版）")
        print("  python generate_article.py <URL> --no-format")
        sys.exit(1)

    url = sys.argv[1]
    output_dir = "articles"
    whisper_model = "base"
    force_whisper = False
    auto_format = True  # 默认启用自动排版
    ai_rewrite = False
    cookies_file = None

    # 解析参数
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--whisper":
            force_whisper = True
        elif sys.argv[i] == "--model" and i + 1 < len(sys.argv):
            whisper_model = sys.argv[i + 1]
            i += 1
        elif sys.argv[i] == "--no-format":
            auto_format = False
        elif sys.argv[i] == "--no-polish":
            # 兼容旧参数
            auto_format = False
        elif sys.argv[i] == "--ai-rewrite":
            ai_rewrite = True
        elif sys.argv[i] == "--polish":
            # 兼容旧参数（现在默认就是启用）
            auto_format = True
        elif sys.argv[i] == "--cookies" and i + 1 < len(sys.argv):
            cookies_file = sys.argv[i + 1]
            i += 1
        elif not sys.argv[i].startswith("--"):
            output_dir = sys.argv[i]
        i += 1

    generate_article(url, output_dir, whisper_model=whisper_model, force_whisper=force_whisper, auto_format=auto_format, ai_rewrite=ai_rewrite, cookies_file=cookies_file)
