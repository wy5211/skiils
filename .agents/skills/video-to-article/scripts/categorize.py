#!/usr/bin/env python3
"""
根据视频标题和频道名称自动分类
"""
import re
import json
from typing import Dict


# 分类关键词映射
CATEGORY_KEYWORDS = {
    "商业财经": [
        "商业", "经济", "金融", "投资", "股票", "创业", "商业模式",
        "营销", "管理", "企业", "公司", "赚钱", "财富", "财经",
        "市场", "行业", "零售", "电商", "品牌", "战略", "运营",
        "财务", "会计", "税务", "基金", "债券", "保险", "银行",
        "经济学", "微观", "宏观", "贸易", "全球化", "利润", "收入",
        "胖东来", "华为", "小米", "阿里巴巴", "腾讯", "字节", "商业分析"
    ],
    "技术编程": [
        "编程", "代码", "开发", "技术", "AI", "算法", "框架",
        "语言", "教程", "Python", "JavaScript", "Java", "C++",
        "前端", "后端", "全栈", "数据库", "服务器", "云",
        "机器学习", "深度学习", "数据科学", "区块链", "加密",
        "软件", "硬件", "网络", "安全", "黑客", "编程语言",
        "API", "DevOps", "测试", "调试", "架构", "设计模式"
    ],
    "教育科普": [
        "科学", "科普", "教育", "学习", "知识", "研究", "历史",
        "文化", "物理", "化学", "生物", "数学", "地理",
        "哲学", "心理学", "社会学", "文学", "艺术", "音乐",
        "教程", "课程", "讲解", "原理", "科普", "探索",
        "发现", "实验", "理论", "百科", "知识"
    ],
    "政治时事": [
        "政治", "新闻", "时事", "社会", "政策", "国际",
        "军事", "外交", "法律", "政府", "选举", "民主",
        "评论", "分析", "报道", "热点", "事件", "局势"
    ],
    "生活娱乐": [
        "生活", "美食", "旅行", "娱乐", "游戏", "运动",
        "健康", "健身", "减肥", "瑜伽", "烹饪", "食谱",
        "电影", "电视剧", "综艺", "动漫", "音乐", "明星",
        "时尚", "美妆", "穿搭", "购物", "家居", "装修",
        "宠物", "汽车", "户外", "露营", "摄影"
    ]
}


def categorize_video(video_info: Dict) -> str:
    """
    根据视频信息自动分类

    Args:
        video_info: 包含 title 和 channel 的字典

    Returns:
        str: 分类名称
    """
    title = video_info.get("title", "").lower()
    channel = video_info.get("channel", "").lower()

    # 合并标题和频道名称进行匹配
    text = f"{title} {channel}"

    # 计算每个分类的匹配分数
    scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword.lower() in text:
                # 标题中的关键词权重更高
                count = title.count(keyword.lower()) * 2
                count += channel.count(keyword.lower())
                score += count
        if score > 0:
            scores[category] = score

    # 返回得分最高的分类
    if scores:
        return max(scores.items(), key=lambda x: x[1])[0]

    # 默认归为"其他"
    return "其他"


def create_category_directories(base_path: str = "articles"):
    """
    创建所有分类目录

    Args:
        base_path: 基础路径
    """
    from pathlib import Path

    categories = list(CATEGORY_KEYWORDS.keys()) + ["其他"]

    for category in categories:
        category_path = Path(base_path) / category
        category_path.mkdir(parents=True, exist_ok=True)

    print(f"✅ 已创建分类目录: {', '.join(categories)}")


def get_all_categories() -> list:
    """
    获取所有分类名称

    Returns:
        list: 分类列表
    """
    return list(CATEGORY_KEYWORDS.keys()) + ["其他"]


if __name__ == '__main__':
    # 测试用例
    test_videos = [
        {"title": "胖东来分掉的这40亿，到底是怎么赚到的？", "channel": "脑洞MrBrain"},
        {"title": "Python异步编程完全指南", "channel": "编程教学"},
        {"title": "量子物理入门：从零开始", "channel": "科普中国"},
        {"title": "2024年全球经济形势分析", "channel": "财经观察"},
        {"title": "如何做出完美的红烧肉", "channel": "美食工坊"},
        {"title": "当前国际局势深度分析", "channel": "新闻观察"},
        {"title": "一个随机视频", "channel": "随机频道"}
    ]

    print("视频分类测试：\n")
    for video in test_videos:
        category = categorize_video(video)
        print(f"📹 {video['title'][:40]:<40} -> 📁 {category}")
