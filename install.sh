#!/bin/bash
# YouTube视频转文章技能 - 安装脚本

set -e

echo "🎬 YouTube视频转文章技能 - 安装脚本"
echo "======================================"
echo ""

# 检查 Python
if ! command -v python3 &>/dev/null; then
    echo "❌ 未找到 Python 3，请先安装 Python"
    exit 1
fi

echo "✅ Python 3 已安装: $(python3 --version)"

# 检查 pip
if ! command -v pip3 &>/dev/null && ! command -v pip &>/dev/null; then
    echo "❌ 未找到 pip，请先安装 pip"
    exit 1
fi

echo "✅ pip 已安装"

# 安装依赖
echo ""
echo "📦 安装依赖..."

if command -v pip3 &>/dev/null; then
    pip3 install yt-dlp
else
    pip install yt-dlp
fi

echo "✅ yt-dlp 安装完成"

# 验证安装
echo ""
echo "🔍 验证安装..."

if command -v yt-dlp &>/dev/null; then
    echo "✅ yt-dlp: $(yt-dlp --version)"
else
    echo "⚠️  yt-dlp 未在 PATH 中，但应该可以通过 Python 使用"
fi

# 创建必要的目录
echo ""
echo "📁 创建目录结构..."

mkdir -p articles/商业财经
mkdir -p articles/技术编程
mkdir -p articles/教育科普
mkdir -p articles/政治时事
mkdir -p articles/生活娱乐
mkdir -p articles/其他

echo "✅ 目录结构创建完成"

# 创建示例索引
if [ ! -f "articles/其他/index.json" ]; then
    cat > articles/其他/index.json << 'EOF'
{
  "articles": [],
  "categories": [],
  "last_updated": null
}
EOF
    echo "✅ 索引文件已创建"
fi

# 测试技能
echo ""
echo "🧪 测试技能..."
python3 .agents/skills/youtube-to-article/scripts/categorize.py

echo ""
echo "======================================"
echo "✅ 安装完成！"
echo ""
echo "📖 使用方法："
echo "  在 Claude Code 中说："
echo "    \"总结这个视频：https://www.youtube.com/watch?v=xxx\""
echo ""
echo "  或直接运行："
echo "    python3 .agents/skills/youtube-to-article/scripts/generate_article.py <URL>"
echo ""
