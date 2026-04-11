#!/usr/bin/env python3
"""
给已润色的文章添加"本文已由 AI 润色"标注
"""
import sys
from pathlib import Path


def add_polish_mark(file_path):
    """
    给文章添加"本文已由 AI 润色"标注

    Args:
        file_path: 文章文件路径

    Returns:
        bool: 是否成功添加
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 检查是否已有标注
        if '本文已由 AI 润色' in content or '本文已AI润色' in content:
            return False

        # 在文件末尾添加标注
        if content.endswith('\n'):
            content += '*本文已由 AI 润色，优化语言表达和内容结构*\n'
        else:
            content += '\n\n*本文已由 AI 润色，优化语言表达和内容结构*\n'

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return True

    except Exception as e:
        print(f"❌ 处理 {file_path.name} 失败: {e}")
        return False


if __name__ == '__main__':
    articles_dir = Path("articles")

    # 需要添加标注的文章列表
    articles = [
        "202604/15-20260330-认真用-Claude-Code-的人-迟早会遇见-Everything-Claude-Code.md",
        "202604/05-20260219-不想穷一辈子一定要看-财富自由的人都在做这3件事.md",
        "202604/01-20250312-理财专家-我研究投资超过三十年-致富的真相跟你想的不一样-初日会客室-周行一-教授.md",
        "202604/10-20260130-老梁-在中国-还有可能赚大钱吗.md",
        "202604/04-20251114-高股息和金融股其实很危险-买台积电不如买0050-一次破解你的投资迷思-周冠男-王志郁-富足今周起-EP32精华.md",
        "202604/07-20260318-人手一个-Agent-20-分钟从-0-到-1-打造一个专属于你的-Agent-AI-时代下最优质的牛马Claude-Code.md",
        "202604/16-20250609-博音-EP178-台积电指定讲师-未来20年-一半企业会倒掉-ft-李河泉.md",
        "202604/11-20251119-台积电前主管-人最可怕的地方-就是能把讨厌的事当成一辈子的志业-初日会客室-郝旭烈.md",
        "202604/09-20240831-老梁-消费降级-天意不可违.md",
        "202604/14-20260325-15-条高频实用的-Claude-Code-技巧-助你快速掌握-Claude-Code.md",
        "202604/03-20251225-段永平全部视频精华大汇总-30年认知精华.md",
        "202604/13-20250604-何立安博士-很少人知道最好的训练法-其实也是最轻松的-初日会客室-何立安.md",
        "202604/08-20260407-顶级投资人不预测市场-只死守这6条原则-普通人刚好相反.md",
        "202604/12-20240904-长期买进的-十大问题-一次解答-投资偏误OUT特别篇-政大-周冠男教授-专访.md",
        "202604/06-20260402-最近爆火的-Harness-Engineering-到底是个啥-一期讲透.md",
    ]

    print("📝 给已润色的文章添加标注...\n")

    success_count = 0
    skip_count = 0

    for article in articles:
        file_path = articles_dir / article
        if not file_path.exists():
            print(f"⚠️  文件不存在: {article}")
            continue

        if add_polish_mark(file_path):
            print(f"✅ 已添加标注: {article}")
            success_count += 1
        else:
            print(f"⏭️  跳过（已有标注）: {article}")
            skip_count += 1

    print(f"\n✨ 完成！成功添加 {success_count} 个标注，跳过 {skip_count} 个")
