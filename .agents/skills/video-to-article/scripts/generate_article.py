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
TRAD_TO_SIMP = {
    '從': '从', '崩潰': '崩溃', '虧損': '亏损', '與': '与', '關': '关', '長': '长',
    '機': '机', '時': '时', '們': '们', '個': '个', '這': '这', '樣': '样',
    '選': '选', '會': '会', '職': '职', '場': '场', '線': '线',
    '練': '练', '轉': '转', '質': '质', '氣': '气', '衛': '卫', '實': '实',
    '驗': '验', '標': '标', '證': '证', '題': '题', '類': '类', '鍵': '键',
    '費': '费', '導': '导', '確': '确', '讓': '让', '試': '试', '識': '识',
    '視': '视', '頻': '频', '門': '门', '問': '问', '產': '产',
    '業': '业', '務': '务', '動': '动', '團': '团', '國': '国',
    '現': '现', '達': '达', '進': '进', '過': '过', '還': '还', '際': '际',
    '濟': '济', '劑': '剂', '記': '记', '設': '设', '計': '计', '頭': '头',
    '學': '学', '覺': '觉', '變': '变', '幾': '几', '開': '开',
    '聯': '联', '網': '网', '絡': '络', '無': '无',
    '號': '号', '筆': '笔', '劃': '划', '聽': '听', '眾': '众',
    '結': '结', '構': '构', '種': '种', '積': '积',
    '極': '极', '點': '点', '難': '难', '僅': '仅', '價': '价',
    '債': '债', '損': '损', '益': '益', '營': '营',
    '戰': '战', '爭': '争', '擴': '扩', '張': '张',
    '經': '经', '營': '营', '畫': '画',
    '備': '备', '態': '态', '勢': '势', '願': '愿',
    '層': '层', '級': '级', '園': '园', '區': '区', '邊': '边',
    '藝': '艺', '術': '术', '讓': '让',
    '據': '据', '準': '准',
    '格': '格', '貨': '货', '幣': '币',
    '項': '项', '目': '目', '條': '条', '件': '件', '細': '细', '節': '节',
    '詳': '详', '況': '况', '狀': '状',
    '齊': '齐', '華': '华', '語': '语',
    '說': '说', '話': '话', '談': '谈', '論': '论', '講': '讲', '讀': '读',
    '寫': '写', '買': '买', '賣': '卖', '賬': '账',
    '財': '财', '富': '富', '貧': '贫', '窮': '穷',
    '貴': '贵', '賤': '贱', '貿': '贸', '易': '易',
    '貸': '贷', '儲': '储', '蓄': '蓄', '貢': '贡', '獻': '献',
    '贈': '赠', '獎': '奖', '賞': '赏', '懲': '惩', '罰': '罚',
    '責': '责', '權': '权', '義': '义',
    '績': '绩', '效': '效', '資': '资',
    '擇': '择', '決': '决', '策': '策',
    '競': '竞', '對': '对', '比': '比', '將': '将', '來': '来',
    '發': '发', '認': '认', '評': '评',
    '討': '讨', '議': '议',
    '達': '达', '遞': '递', '運': '运',
    '退': '退', '出': '出', '入': '入',
    '難': '难', '習': '习', '慣': '惯',
    '踐': '践', '檢': '检', '查': '查',
    '觀': '察', '覽': '览', '觸': '触',
    '感': '感', '知': '知',
    '思': '思', '考': '考', '慮': '虑', '念': '念',
    '腦': '脑', '憶': '忆', '忘': '忘', '懷': '怀', '戀': '恋',
    '愛': '爱', '情': '情',
    '意': '意', '義': '义', '味': '味', '趣': '趣', '興': '兴', '致': '致',
    '觀': '观', '念': '念', '思': '思', '路': '路',
    '竿': '竿', '目': '目',
    '準': '准', '則': '则',
    '規': '规', '律': '律', '原': '原', '理': '理',
    '法': '法', '規': '规', '範': '范', '模': '模', '式': '式',
    '化': '化', '改': '改', '遷': '迁',
    '移': '移', '搖': '摇', '擺': '摆', '震': '震', '蕩': '荡',
    '揚': '扬', '棄': '弃', '拋': '抛', '擲': '掷', '投': '投',
    '復': '复', '溫': '温',
    '複': '复', '演': '演',
    '排': '排', '教': '教', '訓': '训',
    '幹': '干', '闆': '板', '老': '老',
    '工': '工', '店': '店',
    '夥': '伙', '伴': '伴',
    '檔': '档', '合': '合',
    '開': '开',
    '作': '作', '爲': '为', '做': '做',
    '認': '认', '看': '看',
    '稱': '称', '叫': '叫',
    '簡': '简', '体': '体', '體': '体',
    '位': '位', '些': '些', '點': '点',
    '許': '许', '少': '少', '數': '数', '量': '量',
    '總': '总', '全': '全',
    '份': '份', '分': '分',
    '階': '阶', '步': '步', '驟': '骤',
    '時': '时', '期': '期',
    '程': '程', '歷': '历',
    '旅': '旅', '航': '航', '課': '课',
    '教': '教', '學': '学',
    '圍': '围', '境': '境',
    '様': '样', '子': '子',
    '範': '范', '围': '围'
}


def convert_to_simplified(text):
    """将繁体中文转换为简体中文"""
    # 先处理常见词组（较长优先）
    for trad, simp in sorted(TRAD_TO_SIMP.items(), key=lambda x: -len(x[0])):
        text = text.replace(trad, simp)

    # 处理单个字符的转换
    result = []
    for char in text:
        if char in TRAD_TO_SIMP:
            result.append(TRAD_TO_SIMP[char])
        else:
            result.append(char)

    return ''.join(result)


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


def check_subtitles_available(url):
    """
    检查视频是否有可用字幕

    Args:
        url: YouTube视频URL

    Returns:
        tuple: (是否有字幕, 字幕数据)
    """
    try:
        subs_data = extract_subtitles(url)
        if subs_data and subs_data.get('vtt_files'):
            return True, subs_data
        return False, None
    except Exception as e:
        print(f"⚠️  字幕检查出错: {e}")
        return False, None


def download_audio(url, output_dir="/tmp", use_cookies=True):
    """下载视频音频"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    video_id = extract_video_id(url)
    audio_file = output_dir / f"{video_id}.m4a"

    try:
        cmd = ['yt-dlp', '-f', 'bestaudio[ext=m4a]', '-o', str(audio_file)]
        if use_cookies:
            cmd.extend(['--cookies-from-browser', 'chrome'])
        cmd.append(url)

        print("📥 下载音频...")
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0 or not audio_file.exists():
            return None

        print(f"✅ 音频已下载")
        return str(audio_file)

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


def check_needs_ai_rewrite(transcript):
    """
    检查转录文本是否需要AI重写

    Args:
        transcript: 转录文本

    Returns:
        bool: True表示需要AI重写
    """
    # 检查标点符号比例
    total_chars = len(transcript)
    if total_chars == 0:
        return False

    # 统计常见标点符号
    punctuation_count = transcript.count('。') + transcript.count('，') + \
                       transcript.count('！') + transcript.count('？') + \
                       transcript.count('.') + transcript.count(',') + \
                       transcript.count('!') + transcript.count('?')

    # 如果标点符号比例低于2%，说明需要AI重写
    punctuation_ratio = punctuation_count / total_chars
    return punctuation_ratio < 0.02


def generate_article(
    video_url,
    output_dir="articles",
    display=True,
    whisper_model="base",
    force_whisper=False,
    auto_format=True,
    ai_rewrite=False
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
    video_info = get_video_info(video_url)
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
        has_subs, subs_data = check_subtitles_available(video_url)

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

        audio_file = download_audio(video_url)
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

    # 步骤3: 分类
    print("[████████████████░░] 80% - 自动分类...")
    category = categorize_video(video_info)
    print(f"✅ 分类: {category}\n")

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

    # 步骤5: 生成文章
    print("[████████████████████] 100% - 生成文章...")

    # 创建输出目录
    create_category_directories(output_dir)
    category_dir = Path(output_dir) / category
    category_dir.mkdir(parents=True, exist_ok=True)

    # 生成文件名：YYYYMMDD-简体标题（使用视频发布日期）
    # upload_date 格式为 YYYYMMDD，如果不存在则使用当前日期
    video_upload_date = video_info.get('upload_date', '')
    if video_upload_date and len(video_upload_date) >= 8:
        # yt-dlp 返回的格式是 YYYYMMDD，可以直接使用
        date_str = video_upload_date[:8]  # 确保只取前8位
    else:
        # 如果没有发布日期，使用当前日期
        date_str = datetime.now().strftime("%Y%m%d")

    safe_title = sanitize_filename(video_info['title'], max_length=80)

    # 默认不添加额外后缀，只生成一个文件
    # 如果转录文本缺少标点，脚本会输出 NEEDS_AI_POLISH 标记
    # Claude Code 检测到后会直接执行 AI 润色
    filename = f"{date_str}-{safe_title}.md"

    file_path = category_dir / filename

    # 生成文章内容
    if auto_format and organized_content:
        # 使用自动排版后的内容
        summary = organized_content['summary']
        key_points = organized_content['key_points']
        formatted_transcript = organized_content['formatted_content']
        key_quotes = organized_content['key_quotes']
        concepts = organized_content['concepts']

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

    article_content = f"""# {video_info['title']}

**📺 视频信息**
- **频道**: {video_info['channel']}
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
    print(f"📁 分类: {category}")
    print(f"📝 转录方式: {transcript_method}")
    print()

    # 检查是否需要AI润色
    needs_rewrite = check_needs_ai_rewrite(transcript)

    if needs_rewrite or ai_rewrite:
        print("="*60)
        print("NEEDS_AI_POLISH")
        print("="*60)
        print(f"ARTICLE_PATH: {file_path}")
        print("REASON: 转录文字缺少标点符号，需要AI润色为易读文章")
        print("="*60)
        print()
        print("Claude Code 请执行 AI 润色步骤：")
        print(f"1. 读取文章: {file_path}")
        print("2. 提取'详细内容'中的转录文本")
        print("3. 按照润色要求重写为通顺易读的文章")
        print("4. 替换原文件中的'详细内容'部分")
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
        elif not sys.argv[i].startswith("--"):
            output_dir = sys.argv[i]
        i += 1

    generate_article(url, output_dir, whisper_model=whisper_model, force_whisper=force_whisper, auto_format=auto_format, ai_rewrite=ai_rewrite)
