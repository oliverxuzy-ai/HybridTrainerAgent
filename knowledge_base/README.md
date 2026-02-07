# Training Knowledge Base

这是一个为 AI 训练分析提供理论依据的知识库。

## 设计理念

AI 在分析训练数据时，需要基于运动科学理论做出判断。这个知识库就像是 AI 的"教科书"，提供：
- **核心概念**：训练理论的定义和原理
- **应用指导**：如何将理论应用到数据分析
- **关键指标**：需要关注的数值范围和阈值
- **参考文献**：理论来源和学术支持

## 目录结构

```
knowledge_base/
├── fundamentals/           # 基础训练理论
├── training_methods/       # 具体训练方法
├── assessment/             # 评估和监测方法
├── references/             # 学术文献引用
└── config/                 # 知识索引配置
```

## 如何填充内容

### 1. Markdown 文档格式

每个 `.md` 文件应包含以下部分：

```markdown
# [主题名称]

## Core Concepts
定义核心概念和原理

## Application Guidelines
如何应用到实际训练数据分析中

## Key Metrics
关键数值指标和范围
- 正常范围
- 警告阈值
- 最优区间

## References
引用的文献来源
```

### 2. 添加新主题

要添加新的知识主题：

1. 在适当的目录下创建 `.md` 文件
2. 按照上述格式填写内容
3. 在 `config/knowledge_index.json` 中添加条目：

```json
{
  "file": "category/your_topic.md",
  "topics": ["topic1", "topic2"],
  "use_cases": ["use_case1", "use_case2"]
}
```

### 3. 更新文献引用

在 `references/` 目录下维护文献列表：

**papers.json** - 学术论文
```json
{
  "id": "unique_id",
  "title": "论文标题",
  "authors": "作者",
  "year": 2023,
  "journal": "期刊名",
  "topics": ["相关主题"],
  "key_findings": "核心发现"
}
```

**books.json** - 书籍
```json
{
  "id": "unique_id",
  "title": "书名",
  "author": "作者",
  "year": 2023,
  "topics": ["相关主题"],
  "key_concepts": "核心概念"
}
```

## 推荐文献来源

### 基础训练理论
- Training and Racing with a Power Meter (Coggan & Allen)
- Science of Running (Steve Magness)
- The Science of Sport (Tucker & Dugas)

### 学术期刊
- Journal of Applied Physiology
- Medicine & Science in Sports & Exercise
- Sports Medicine
- European Journal of Applied Physiology

### 在线资源
- PubMed (医学/运动科学论文)
- Google Scholar
- ResearchGate

## 使用建议

1. **保持科学严谨**：引用可靠来源，避免伪科学
2. **注重实用性**：理论要能应用到实际数据分析
3. **定期更新**：运动科学在不断发展，定期更新知识
4. **结构清晰**：便于 AI 快速定位和理解

## 当前状态

所有文档目前使用占位符。需要根据可靠的运动科学文献填充实际内容。
