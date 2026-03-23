---
name: article-polisher
description: "将生硬的视频转录文字润色成易读的结构化文章"
category: content
risk: safe
source: custom
tags: "[article, polish, rewrite, summary, chinese]"
date_added: "2026-03-23"
---

# article-polisher

## Purpose

将YouTube视频转录生成的生硬文字，通过AI重新整理、润色，转换成通顺易读的结构化文章。

## When to Use This Skill

- 已生成视频转录，但文字生硬难懂
- 需要将原始转录转换为易读文章
- 想要提取核心观点和关键信息
- 需要生成结构化的总结

## Workflow

### Step 1: 读取转录文件

```bash
# 查找最新的文章文件
find articles/ -name "*.md" -type f -mtime -1 -exec ls -lt {} + | head -1
```

### Step 2: 提取转录内容

读取文章中的"完整转录"部分

### Step 3: AI润色和重组

使用Claude AI进行：
- 提取核心观点
- 重新组织语言
- 添加段落分隔
- 生成易读结构

### Step 4: 更新文章

将润色后的内容写回文件

---

## 使用方法

### 方式1：指定文件润色

```bash
python3 .agents/skills/article-polisher/polish_article.py <文章文件路径>
```

### 方式2：润色最新文章

```bash
# 自动查找并润色最新的文章
python3 .agents/skills/article-polisher/polish_article.py --latest
```

### 方式3：润色指定目录

```bash
python3 .agents/skills/article-polisher/polish_article.py --dir articles/商业财经
```

---

## 文章结构

润色后的文章包含：

```markdown
# [视频标题]

**📺 视频信息**
- **频道**: [频道名称]
- **时长**: [时长]

---

## 📊 一句话总结

[用1-2句话概括视频核心主题]

---

## 💡 核心观点（3-5个）

1. **观点1**: [详细解释]
2. **观点2**: [详细解释]
3. **观点3**: [详细解释]

---

## 📝 详细内容

### [章节1标题]

[润色后的内容，语言通顺，逻辑清晰]

### [章节2标题]

[继续...]
---

## 🔑 关键金句

> "[提炼出的精辟语句]"

---

## 📚 重要概念

- **[概念1]**: [解释]
- **[概念2]**: [解释]

---

## 📌 总结与启示

[总结视频的价值和可执行的启示]

---

## 🏷️ 标签
#标签1 #标签2
```

---

## Triggers

- "润色这篇文章"
- "整理视频文章"
- "把转录改成易读文章"
- "重写这篇文章"
- "优化文章内容"

---

## Requirements

- 需要Claude API访问权限
- 生成的转录文章文件

---

## Version

**Version:** 1.0.0
**Last Updated:** 2026-03-23
