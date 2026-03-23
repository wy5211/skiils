#!/usr/bin/env python3
"""
YouTube视频转文章 - 增强版（使用 Whisper 生成本地字幕）
支持无字幕视频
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

from parse_vtt import parse_vtt
from categorize import categorize_video, create_category_directories
from update_index import add_to_index


# 繁简体映射表（与 generate_article.py 保持一致）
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
    for trad, simp in sorted(TRAD_TO_SIMP.items(), key=lambda x: -len(x[0])):
        text = text.replace(trad, simp)
    result = []
    for char in text:
        if char in TRAD_TO_SIMP:
            result.append(TRAD_TO_SIMP[char])
        else:
            result.append(char)
    return ''.join(result)


def sanitize_filename(title, max_length=80):
    """清理和格式化文件名"""
    title = convert_to_simplified(title)
    cleaned = []
    for c in title:
        if c.isalnum() or c in (' ', '-', '_'):
            cleaned.append(c)
        elif c in ('【', '】', '(', ')', '（', '）', '「', '」', '『', '』'):
            cleaned.append('_')
        elif c in ('，', '。', '、', '：', '；', '！', '？', '…'):
            cleaned.append('_')
    title = ''.join(cleaned)
    title = re.sub(r'[-_\s]+', '-', title)
    title = title.strip('-_')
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


def extract_video_id(url):
    """从YouTube URL提取视频ID"""
    patterns = [
        r'youtube\.com/watch\?v=([^&]+)',
        r'youtu\.be/([^?]+)',
        r'youtube\.com/embed/([^?]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_video_info(url, use_cookies=True):
    """获取视频信息"""
    try:
        cmd = ['yt-dlp', '--dump-json', '--no-playlist']
        if use_cookies:
            cmd.extend(['--cookies-from-browser', 'chrome'])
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
    except Exception as e:
        print(f"❌ 获取视频信息失败: {e}")
        return None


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

        if result.returncode != 0:
            print(f"❌ 音频下载失败: {result.stderr}")
            return None

        if audio_file.exists():
            print(f"✅ 音频已下载: {audio_file}")
            return str(audio_file)
        else:
            print("❌ 音频文件未找到")
            return None

    except Exception as e:
        print(f"❌ 下载音频时出错: {e}")
        return None


def transcribe_with_whisper(audio_file, model_size="base"):
    """
    使用 Whisper 转录音频

    Args:
        audio_file: 音频文件路径
        model_size: 模型大小 (tiny, base, small, medium, large)
                   base 是速度和准确性的平衡点

    Returns:
        str: 转录文本
    """
    try:
        import whisper

        print(f"🤖 加载 Whisper 模型 ({model_size})...")
        model = whisper.load_model(model_size)

        print("🎙️ 正在转录音频...")
        result = model.transcribe(
            audio_file,
            language='zh',  # 指定中文
            task='transcribe',
            verbose=False
        )

        transcript = result['text'].strip()
        print(f"✅ 转录完成: {len(transcript)} 字符")

        # 获取时间戳信息
        segments = result.get('segments', [])
        print(f"📊 识别了 {len(segments)} 个片段")

        return transcript, segments

    except ImportError:
        print("❌ Whisper 未安装")
        print("请运行: pip install openai-whisper")
        return None, None
    except Exception as e:
        print(f"❌ 转录失败: {e}")
        return None, None


def format_duration(seconds):
    """格式化时长"""
    if not seconds:
        return "未知"
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"


def generate_article_with_whisper(
    video_url,
    output_dir="articles",
    model_size="base",
    display=True
):
    """
    使用 Whisper 生成文章

    Args:
        video_url: YouTube视频URL
        output_dir: 输出目录
        model_size: Whisper 模型大小
        display: 是否在终端显示

    Returns:
        str: 文章文件路径
    """
    print("\n" + "="*60)
    print("🎬 YouTube视频转文章 (Whisper增强版)")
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

    # 步骤2: 下载音频
    print("[████████░░░░░░░░░░] 40% - 下载音频...")
    audio_file = download_audio(video_url)
    if not audio_file:
        print("❌ 音频下载失败")
        return None
    print()

    # 步骤3: 使用 Whisper 转录
    print("[████████████░░░░░░] 60% - Whisper 转录中...")
    print("⏳ 这可能需要几分钟，请耐心等待...")
    transcript, segments = transcribe_with_whisper(audio_file, model_size)

    if not transcript:
        print("❌ 转录失败")
        return None

    print(f"✅ 转录完成: {len(transcript)} 字符\n")

    # 清理音频文件
    try:
        os.remove(audio_file)
        print("🗑️  已清理临时音频文件\n")
    except:
        pass

    # 步骤4: 分类
    print("[████████████████░░] 80% - 自动分类...")
    category = categorize_video(video_info)
    print(f"✅ 分类: {category}\n")

    # 步骤5: 生成文章
    print("[████████████████████] 100% - 生成文章...")

    # 创建输出目录
    create_category_directories(output_dir)
    category_dir = Path(output_dir) / category
    category_dir.mkdir(parents=True, exist_ok=True)

    # 生成文件名：YYYYMMDD-简体标题
    date_str = datetime.now().strftime("%Y%m%d")
    safe_title = sanitize_filename(video_info['title'], max_length=80)
    filename = f"{date_str}-{safe_title}.md"
    file_path = category_dir / filename

    # 生成文章内容
    # 格式化转录文本为段落
    formatted_transcript = format_transcript_paragraphs(transcript, sentences_per_paragraph=5)

    article_content = f"""# {video_info['title']}

**📺 视频信息**
- **频道**: {video_info['channel']}
- **时长**: {format_duration(video_info['duration']) if video_info['duration'] else '未知'}
- **发布日期**: {video_info.get('upload_date', '未知')}
- **视频URL**: {video_url}
- **文章生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
- **转录方式**: Whisper AI ({model_size} 模型)

---

## 📊 一句话总结

（视频核心主题概括）

---

## 💡 核心观点

- （核心观点1）
- （核心观点2）
- （核心观点3）

---

## 📝 详细内容

### 完整转录

以下是由 Whisper AI 自动转录的视频内容：

{formatted_transcript}

---

## 🔑 关键金句

> （从转录内容中提取的关键金句）

---

## 📚 重要概念

- **概念**: 解释

---

## 📌 总结与启示

（基于内容的总结）

---

## 🏷️ 标签

#{category.replace(' ', '')} #视频总结 #Whisper转录

---

*本文由 YouTube视频转文章技能 + Whisper AI 自动生成*
"""

    # 保存文章
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(article_content)

    # 更新索引
    add_to_index({
        "title": video_info['title'],
        "video_id": video_id,
        "channel": video_info['channel'],
        "category": category,
        "file_path": str(file_path.relative_to(output_dir)),
        "tags": [category.replace(' ', ''), "Whisper转录"]
    })

    print(f"\n✅ 文章已保存: {file_path}")
    print(f"📁 分类: {category}")
    print()

    # 显示文章内容
    if display:
        print("="*60)
        print("📄 文章内容")
        print("="*60)
        # 只显示部分内容，避免太长
        lines = article_content.split('\n')
        if len(lines) > 100:
            print('\n'.join(lines[:100]))
            print(f"\n... (省略 {len(lines)-100} 行，完整内容请查看文件)")
        else:
            print(article_content)

    return str(file_path)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python generate_article_whisper.py <YouTube_URL> [输出目录] [模型大小]")
        print("\n模型大小选项:")
        print("  tiny   - 最快，准确性较低")
        print("  base   - 推荐（默认）")
        print("  small  - 更准确")
        print("  medium - 很准确，较慢")
        print("  large  - 最准确，最慢")
        print("\n示例:")
        print("  python generate_article_whisper.py https://www.youtube.com/watch?v=xxx")
        print("  python generate_article_whisper.py https://www.youtube.com/watch?v=xxx articles base")
        sys.exit(1)

    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "articles"
    model_size = sys.argv[3] if len(sys.argv) > 3 else "base"

    generate_article_with_whisper(url, output_dir, model_size)
