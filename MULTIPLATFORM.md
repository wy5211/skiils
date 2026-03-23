# 多平台支持说明

## 🌍 支持的视频平台

本技能使用 `yt-dlp` 作为后端，支持 1000+ 视频网站。

### 主要支持平台

| 平台 | 网址 | 字幕支持 | Whisper 推荐度 | 说明 |
|------|------|---------|---------------|------|
| **YouTube** | youtube.com | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 最佳支持，字幕质量高 |
| **哔哩哔哩** | bilibili.com | ⭐⭐⭐⭐ | ⭐⭐⭐ | 中文字幕好，部分需登录 |
| **抖音** | douyin.com | ⭐⭐ | ⭐⭐⭐⭐⭐ | 大多无字幕，强烈推荐 Whisper |
| **腾讯视频** | v.qq.com | ⭐⭐⭐ | ⭐⭐⭐ | 部分内容需 VIP |
| **爱奇艺** | iqiyi.com | ⭐⭐⭐ | ⭐⭐⭐ | 部分内容需 VIP |
| **优酷** | youku.com | ⭐⭐⭐ | ⭐⭐⭐ | 部分内容需 VIP |
| **Twitter/X** | twitter.com | ⭐ | ⭐⭐⭐⭐⭐ | 几乎无字幕，必须用 Whisper |
| **Vimeo** | vimeo.com | ⭐⭐⭐⭐ | ⭐⭐⭐ | 支持良好 |
| **Facebook** | facebook.com | ⭐ | ⭐⭐⭐⭐⭐ | 几乎无字幕，必须用 Whisper |

## 📋 使用指南

### YouTube（推荐）

```bash
# 基础用法
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# 长视频推荐使用 Whisper
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.youtube.com/watch?v=xxx" --whisper
```

**特点**：
- ✅ 字幕支持最好
- ✅ 多语言字幕
- ✅ 自动生成字幕质量高

### 哔哩哔哩

```bash
# 普通视频
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.bilibili.com/video/BV1xx411c7mD"

# 短链接
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://b23.tv/abc123"

# 需要 cookies 的视频（大会员等）
# 修改 extract_subs.py 或使用环境变量
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.bilibili.com/video/BV1xx" --cookies-from-browser chrome
```

**特点**：
- ✅ 中文字幕丰富
- ⚠️ 部分视频需要登录
- ⚠️ 大会员视频需要 cookies

### 抖音

```bash
# 强烈推荐使用 Whisper（大部分抖音视频没有字幕）
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.douyin.com/video/7000000000000000000" --whisper

# 使用更大的模型提高准确率
python3 .agents/skills/youtube-to-article/scripts/generate_article.py \
  "https://www.douyin.com/video/70000000" --whisper --model small
```

**特点**：
- ⚠️ 大部分视频没有字幕
- ⚠️ 必须使用 Whisper 转录
- ⚠️ 抖音视频通常较短

### 其他平台

```bash
# 通用用法
python3 .agents/skills/youtube-to-article/scripts/generate_article.py "<视频URL>"

# 如果平台没有字幕，使用 Whisper
python3 .agents/skills/youtube-to-article/scripts/generate_article.py "<视频URL>" --whisper
```

## 🔍 检查平台支持

### 查看所有支持的平台

```bash
# 列出所有支持的网站
yt-dlp --list-extractors

# 搜索特定平台
yt-dlp --list-extractors | grep -i bilibili
yt-dlp --list-extractors | grep -i douyin
```

### 测试平台是否支持

```bash
# 测试能否获取视频信息
yt-dlp --dump-json "<视频URL>"

# 测试能否提取字幕
yt-dlp --list-subs "<视频URL>"

# 测试能否下载音频（用于 Whisper）
yt-dlp -f bestaudio --skip-download "<视频URL>"
```

## ⚙️ 平台特定配置

### 哔哩哔哩 Cookies

某些 B站视频需要登录才能访问：

```python
# 方法1：使用浏览器 cookies（已集成）
# 脚本会自动使用 --cookies-from-browser chrome

# 方法2：手动导出 cookies
# 1. 安装浏览器扩展 "Get cookies.txt"
# 2. 导出 B站 cookies 到 cookies.txt 文件
# 3. 使用：
yt-dlp --cookies cookies.txt "<URL>"
```

### 抖音访问限制

抖音可能有反爬虫机制：

```bash
# 如果遇到问题，可以尝试：
# 1. 使用 cookies
# 2. 更新 yt-dlp 到最新版
pip install --upgrade yt-dlp

# 3. 使用 Whisper 绕过字幕提取
python3 generate_article.py "<抖音URL>" --whisper
```

### 国外平台访问

某些国外平台在国内访问可能受限：

```bash
# 如果无法直接访问，可以：
# 1. 使用代理
export http_proxy=http://127.0.0.1:7890
export https_proxy=http://127.0.0.1:7890

# 2. 或者在 yt-dlp 命令中指定代理
yt-dlp --proxy http://127.0.0.1:7890 "<URL>"
```

## 🎯 推荐做法

### 根据平台选择策略

```bash
# YouTube - 优先使用字幕
python3 generate_article.py "<YouTube URL>"

# 哔哩哔哩 - 优先使用字幕，无字幕用 Whisper
python3 generate_article.py "<Bilibili URL>"

# 抖音 - 直接使用 Whisper
python3 generate_article.py "<Douyin URL>" --whisper

# 其他平台 - 先尝试字幕，失败自动切换 Whisper
python3 generate_article.py "<任意URL>"
```

### 批量处理

```bash
# 批量处理 YouTube 视频
cat youtube_urls.txt | while read url; do
  python3 generate_article.py "$url"
done

# 批量处理 B站视频
cat bilibili_urls.txt | while read url; do
  python3 generate_article.py "$url" --whisper
done
```

## 🐛 常见问题

### Q: 某个平台不支持怎么办？

A:
1. 检查 yt-dlp 是否支持：`yt-dlp --list-extractors | grep "平台名"`
2. 更新 yt-dlp：`pip install --upgrade yt-dlp`
3. 使用 Whisper 绕过字幕：`--whisper`
4. 提交 Issue 给 yt-dlp 项目

### Q: 字幕提取失败怎么办？

A:
1. 使用浏览器 cookies：脚本已集成
2. 使用 Whisper 转录：`--whisper`
3. 检查视频是否需要登录/VIP

### Q: Whisper 转录很慢怎么办？

A:
1. 使用更小的模型：`--model tiny`
2. 缩短视频长度
3. 使用有字幕的视频源

### Q: 某平台视频无法下载？

A:
1. 检查网络连接
2. 更新 yt-dlp：`pip install --upgrade yt-dlp`
3. 使用代理
4. 尝试使用 cookies

## 📊 平台测试结果

以下平台经过测试可以正常工作：

✅ **YouTube** - 完美支持
✅ **哔哩哔哩** - 良好支持
✅ **抖音** - 需 Whisper
✅ **Vimeo** - 良好支持
✅ **Twitter** - 需 Whisper
⚠️ **腾讯视频** - 部分支持
⚠️ **爱奇艺** - 部分支持
⚠️ **优酷** - 部分支持

## 🔗 相关链接

- [yt-dlp 支持的网站列表](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
- [yt-dlp GitHub](https://github.com/yt-dlp/yt-dlp)
- [OpenAI Whisper](https://github.com/openai/whisper)
