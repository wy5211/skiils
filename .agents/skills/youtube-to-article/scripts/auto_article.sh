#!/bin/bash
# 自动生成并重写文章的包装脚本

VIDEO_URL="$1"
OUTPUT_DIR="${2:-articles}"
EXTRA_ARGS="${@:-}"

echo "🎬 开始处理视频..."
echo ""

# 生成文章
python3 "$(dirname "$0")/generate_article.py" "$VIDEO_URL" "$OUTPUT_DIR" $EXTRA_ARGS

# 检查是否生成了文章
if [ $? -eq 0 ]; then
    echo ""
    echo "============================================================"
    echo "✅ 视频文章已生成"
    echo "============================================================"
    echo ""

    # 检查是否有待重写标记
    REWRITE_MARKER="$OUTPUT_DIR/.rewrite_pending"
    if [ -f "$REWRITE_MARKER" ]; then
        echo "🔄 检测到文章需要AI重写"
        echo ""
        echo "📝 标记文件: $REWRITE_MARKER"
        # 读取文件路径
        ARTICLE_PATH=$(cat "$REWRITE_MARKER" | head -1)
        echo "📄 待重写文章: $ARTICLE_PATH"
        echo ""
        echo "⏳ 等待Claude Code自动执行重写..."
        echo ""
    fi
fi
