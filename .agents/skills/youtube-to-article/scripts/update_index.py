#!/usr/bin/env python3
"""
更新文章索引数据库
"""
import json
from pathlib import Path
from datetime import datetime


INDEX_FILE = "articles/其他/index.json"


def init_index():
    """
    初始化索引文件

    Returns:
        dict: 索引数据结构
    """
    index_path = Path(INDEX_FILE)
    index_path.parent.mkdir(parents=True, exist_ok=True)

    if index_path.exists():
        with open(index_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    # 创建新的索引
    return {
        "articles": [],
        "categories": [],
        "last_updated": datetime.now().isoformat()
    }


def add_to_index(article_info):
    """
    添加文章到索引

    Args:
        article_info: 文章信息字典
            - title: 文章标题
            - video_id: 视频ID
            - channel: 频道名称
            - category: 分类
            - file_path: 文件路径
            - tags: 标签列表（可选）
    """
    index = init_index()
    index_path = Path(INDEX_FILE)

    # 检查是否已存在
    for article in index["articles"]:
        if article["video_id"] == article_info.get("video_id"):
            print(f"⚠️  视频 {article_info.get('video_id')} 已在索引中")
            return

    # 添加新文章
    new_article = {
        "title": article_info.get("title", ""),
        "video_id": article_info.get("video_id", ""),
        "channel": article_info.get("channel", ""),
        "category": article_info.get("category", "其他"),
        "file_path": article_info.get("file_path", ""),
        "created_at": datetime.now().strftime("%Y-%m-%d"),
        "tags": article_info.get("tags", [])
    }

    index["articles"].append(new_article)

    # 更新分类列表
    categories = set(a["category"] for a in index["articles"])
    index["categories"] = sorted(categories)
    index["last_updated"] = datetime.now().isoformat()

    # 保存索引
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    print(f"✅ 已更新索引: {len(index['articles'])} 篇文章")


def search_index(keyword):
    """
    在索引中搜索文章

    Args:
        keyword: 搜索关键词

    Returns:
        list: 匹配的文章列表
    """
    index = init_index()
    results = []

    keyword_lower = keyword.lower()
    for article in index["articles"]:
        if (keyword_lower in article["title"].lower() or
            keyword_lower in article["channel"].lower() or
            keyword_lower in article["category"].lower() or
            any(keyword_lower in tag.lower() for tag in article.get("tags", []))):
            results.append(article)

    return results


def list_by_category(category):
    """
    列出指定分类的所有文章

    Args:
        category: 分类名称

    Returns:
        list: 文章列表
    """
    index = init_index()
    return [a for a in index["articles"] if a["category"] == category]


def get_stats():
    """
    获取索引统计信息

    Returns:
        dict: 统计信息
    """
    index = init_index()

    stats = {
        "total_articles": len(index["articles"]),
        "categories": {}
    }

    for article in index["articles"]:
        cat = article["category"]
        stats["categories"][cat] = stats["categories"].get(cat, 0) + 1

    return stats


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        # 显示统计信息
        stats = get_stats()
        print("📊 文章索引统计:")
        print(f"   总文章数: {stats['total_articles']}")
        print("\n   按分类统计:")
        for cat, count in sorted(stats["categories"].items()):
            print(f"   - {cat}: {count} 篇")
    elif sys.argv[1] == "search" and len(sys.argv) > 2:
        # 搜索文章
        results = search_index(sys.argv[2])
        print(f"🔍 搜索 '{sys.argv[2]}' 的结果:")
        for article in results:
            print(f"   - {article['title']} ({article['category']})")
    elif sys.argv[1] == "add" and len(sys.argv) > 2:
        # 添加到索引（从命令行）
        # 用法: python update_index.py add <file_path> <video_id> <category> <title> <channel>
        article_info = {
            "file_path": sys.argv[2],
            "video_id": sys.argv[3] if len(sys.argv) > 3 else "",
            "category": sys.argv[4] if len(sys.argv) > 4 else "其他",
            "title": sys.argv[5] if len(sys.argv) > 5 else "",
            "channel": sys.argv[6] if len(sys.argv) > 6 else ""
        }
        add_to_index(article_info)
