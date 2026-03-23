# Changelog

## [2.2.0] - 2026-03-23

### 🎉 重大更新：AI润色默认启用

**行为变更：**
- ✨ **AI润色默认启用** - 所有生成的文章自动进行AI润色处理
- 📝 **文件命名** - 润色后的文章自动添加 `-polished` 后缀
- 📅 **日期使用视频发布日期** - 文件名使用视频原始发布日期而非当前日期
- 🎯 **内容提取** - 自动提取核心观点、金句、概念

**日期处理改进：**
- 文件名中的日期现在使用视频的发布日期（upload_date）
- 格式：`YYYYMMDD-简体标题-polished.md`
- 例如：`20260321-胖东来分掉的这40亿-polished.md`
- 如果视频没有发布日期，则回退到使用当前日期
- 文章内容中同时显示"发布日期"和"文章生成时间"

**新增功能：**
- `polish_transcript_auto()` - 自动AI润色主函数
- `extract_key_points()` - 智能提取核心观点（基于关键词信号）
- `extract_key_quotes()` - 提取关键金句（引号和哲理语言）
- `generate_summary()` - 生成一句话总结
- `extract_concepts()` - 识别重要概念和定义

**文章结构增强：**
自动生成的文章现在包含：
- 📊 **一句话总结** - 自动提炼核心主题
- 💡 **核心观点** - 3-5个主要观点
- 📝 **详细内容** - 优化后的段落结构
- 🔑 **关键金句** - 精辟语句引用
- 📚 **重要概念** - 概念解释
- 📌 **总结与启示** - 可执行的总结

**命令行参数更新：**
- `--no-polish` - 新增参数，禁用AI润色（生成原始转录）
- `--polish` - 保留以向后兼容（现在默认就是启用）

**使用示例：**
```bash
# 默认生成AI润色文章（推荐）
python3 generate_article.py <URL>
# 输出: 20260321-视频标题-polished.md (使用视频发布日期)

# 生成原始转录（不润色）
python3 generate_article.py <URL> --no-polish
# 输出: 20260321-视频标题.md (使用视频发布日期)
```

**文档更新：**
- 更新 SKILL.md - 说明默认启用AI润色
- 更新 README.md - 新的使用示例和说明
- 更新项目主 README.md

---

## [2.1.0] - 2026-03-23

### 新增功能

**AI文章润色支持：**
- 添加 `--polish` 参数
- 集成 article-polisher 技能
- 生成带润色提示的文章

---

## [2.0.0] - 2026-03-23

### 🎉 重大更新：智能双模式转录

**新增功能：**
- ✨ **Whisper AI 集成** - 自动处理无字幕视频
- 🔄 **智能方案切换** - 有字幕用字幕，无字幕自动切换到 Whisper
- 📥 **音频下载** - 自动下载视频音频用于转录
- 🤖 **多模型支持** - 支持 5 种 Whisper 模型（tiny/base/small/medium/large）

**工作流程优化：**
```
检查字幕
  ├─ 有字幕 → 快速提取字幕 → 生成文章
  └─ 无字幕 → 下载音频 → Whisper转录 → 生成文章
```

**新增参数：**
- `--whisper` - 强制使用 Whisper 转录
- `--model SIZE` - 选择 Whisper 模型大小

**依赖更新：**
- 新增：`openai-whisper` (可选)
- 新增：`ffmpeg` (Whisper 需要)

**示例：**
```bash
# 自动检测
python3 generate_article.py <URL>

# 强制使用 Whisper
python3 generate_article.py <URL> --whisper

# 使用更准确的模型
python3 generate_article.py <URL> --whisper --model small
```

**文件变化：**
- 重写 `generate_article.py` - 集成智能切换逻辑
- 新增 `generate_article_whisper.py` - 独立的 Whisper 版本（保留）
- 更新 `SKILL.md` - 添加 Whisper 说明
- 更新 `README.md` - 更新文档和示例

---

## [1.0.0] - 2026-03-23

### Added
- 🎉 初始版本发布
- ✅ 使用 yt-dlp 提取YouTube视频字幕
- ✅ 支持浏览器 cookies（Chrome、Firefox、Safari、Edge）
- ✅ 多语言字幕支持（简体中文 > 繁体中文 > 英文）
- ✅ VTT字幕解析和清理
- ✅ 智能分类系统（6大类别）
- ✅ 结构化文章模板
- ✅ 自动文件归档到 `articles/` 目录
- ✅ 文章索引数据库 (index.json)
- ✅ 终端显示文章内容

### Features
- **字幕提取** (extract_subs.py)
  - 支持多种YouTube URL格式
  - 自动获取视频元信息（标题、频道、时长等）
  - 浏览器cookies支持，提高访问成功率

- **字幕解析** (parse_vtt.py)
  - 清理VTT格式的时间戳和样式
  - 移除重复内容和音效标记
  - 生成干净的转录文本

- **智能分类** (categorize.py)
  - 基于关键词匹配
  - 支持用户配置分类规则

- **文章生成** (generate_article.py)
  - 整合所有组件
  - 调用AI生成文章
  - 保存文件并显示内容

- **索引管理** (update_index.py)
  - 文章元数据记录
  - 按分类统计
  - 支持搜索功能

### File Structure
```
.youtube-to-article/
├── SKILL.md                 # 技能定义和触发词
├── README.md                # 使用文档
├── CHANGELOG.md             # 版本历史
├── scripts/
│   ├── extract_subs.py      # 字幕提取
│   ├── parse_vtt.py         # 字幕解析
│   ├── categorize.py        # 智能分类
│   ├── generate_article.py  # 文章生成（主脚本）
│   └── update_index.py      # 索引管理
└── templates/
    └── article-template.md  # 文章模板
```

### Usage
```bash
# 触发方式
"总结这个视频：https://www.youtube.com/watch?v=xxx"
"把这个视频转成文章"
"YouTube视频转文章"

# 直接运行脚本
python3 .agents/skills/youtube-to-article/scripts/generate_article.py <URL>
```

### Requirements
- Python 3.x
- yt-dlp (`pip install yt-dlp`)

---

## Future Plans

### [2.1.0] - Planned
- [ ] 批量处理多个视频
- [ ] 自定义文章模板
- [ ] 导出为其他格式（PDF、EPUB）
- [ ] 集成到Obsidian

### [2.2.0] - Planned
- [ ] 生成文章的思维导图
- [ ] 文章搜索和过滤功能
- [ ] 进度保存和恢复
- [ ] 多语言文章生成
- [ ] 支持更多视频平台（Bilibili、Vimeo等）
