# HybridTrainer

训练数据获取和分析工具

## 设置步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Strava API

1. 访问 [Strava API Settings](https://www.strava.com/settings/api)
2. 创建应用（如果还没有）
3. 获取以下信息：
   - Client ID
   - Client Secret
4. 获取 Refresh Token（使用 OAuth 流程）

**获取 Refresh Token 的简单方法：**

```bash
# 1. 在浏览器中访问（替换 YOUR_CLIENT_ID）：
https://www.strava.com/oauth/authorize?client_id=YOUR_CLIENT_ID&response_type=code&redirect_uri=http://localhost&approval_prompt=force&scope=activity:read_all

# 2. 授权后，会重定向到 http://localhost/?code=AUTHORIZATION_CODE
#    复制 URL 中的 code

# 3. 用 code 换取 refresh token：
curl -X POST https://www.strava.com/oauth/token \
  -d client_id=YOUR_CLIENT_ID \
  -d client_secret=YOUR_CLIENT_SECRET \
  -d code=AUTHORIZATION_CODE \
  -d grant_type=authorization_code

# 4. 响应中的 refresh_token 就是你需要的
```

### 3. 更新配置文件

编辑 `config/config.json`，填入你的 Strava 凭证：

```json
{
  "strava": {
    "client_id": "你的 Client ID",
    "client_secret": "你的 Client Secret",
    "refresh_token": "你的 Refresh Token"
  }
}
```

## 使用方法

### 获取 Strava 训练数据

```bash
python fetch_strava_data.py
```

这会：
- 获取最近 30 天的活动（可在 config.json 中调整）
- 保存原始数据到 `data/raw/strava/`
- 保存处理后的数据到 `data/processed/training/`

### 数据结构

**原始数据**（`data/raw/strava/`）：
- 文件名格式：`{activity_id}_{date}.json`
- 完整的 Strava API 响应

**处理后数据**（`data/processed/training/`）：
- 文件名格式：`YYYY-MM-DD.json`
- 按日期聚合，提取关键训练指标
- 优化供 AI 分析使用

## 项目结构

```
HybridTrainer/
├── data/
│   ├── raw/strava/          # Strava 原始数据
│   ├── processed/training/  # 处理后的训练数据
│   └── recovery/            # Apple Health 恢复数据
├── knowledge_base/          # 训练理论知识库
│   ├── fundamentals/        # 基础理论
│   ├── training_methods/    # 训练方法
│   ├── assessment/          # 评估方法
│   ├── references/          # 学术文献
│   └── config/              # 知识索引
├── src/
│   ├── data_fetchers/       # 数据获取模块
│   ├── data_processors/     # 数据处理模块
│   └── knowledge_loader.py  # 知识库加载器
├── config/
│   └── config.json          # 配置文件
├── fetch_strava_data.py     # 主数据获取脚本
└── requirements.txt         # Python 依赖
```

## 训练理论知识库

### 概述

知识库为 AI 分析提供训练理论依据。采用分层结构组织运动科学知识。

### 知识库结构

**fundamentals/** - 基础理论
- `training_load.md` - 训练负荷理论（TSS, CTL, ATL）
- `heart_rate_zones.md` - 心率区间训练
- `periodization.md` - 周期化训练
- `recovery_science.md` - 恢复科学

**training_methods/** - 训练方法
- `running/` - 跑步训练方法
  - `easy_runs.md` - 轻松跑
  - `tempo_runs.md` - 节奏跑
  - `intervals.md` - 间歇训练
  - `long_runs.md` - 长距离跑
- `strength/` - 力量训练方法
  - `concurrent_training.md` - 力量+耐力混合训练

**assessment/** - 评估方法
- `overtraining.md` - 过度训练识别
- `readiness.md` - 训练准备度评估
- `progress_tracking.md` - 进度追踪

### 使用知识库

```python
from src.knowledge_loader import KnowledgeLoader

# 初始化知识加载器
loader = KnowledgeLoader()

# 方法 1: 按主题获取知识
docs = loader.get_documents_by_topic('training_load')

# 方法 2: 按用例获取知识
docs = loader.get_documents_by_use_case('session_evaluation')

# 方法 3: 使用预定义查询类型
context = loader.get_query_context('analyze_training_load')

# 传递给 AI 模型进行分析
# prompt = f"Knowledge: {context}\n\nData: {training_data}\n\nAnalyze..."
```

### 预定义查询类型

- `analyze_training_load` - 分析训练负荷
- `evaluate_session` - 评估训练课
- `assess_recovery` - 评估恢复状况
- `check_progress` - 检查训练进度
- `hybrid_training` - 混合训练分析

### 运行示例

```bash
# 查看知识库功能演示
python example_analysis_with_knowledge.py
```

### 填充知识内容

当前知识库使用占位符。实际使用时需要：
1. 替换 Markdown 文件中的占位符为真实训练理论
2. 更新 `references/papers.json` 和 `references/books.json` 添加文献引用
3. 根据需要扩展新的主题和用例

## 下一步

- [ ] 填充知识库内容（训练理论文献）
- [ ] Apple Health 数据导入功能
- [ ] 实现完整的 AI 分析流程
- [ ] 数据可视化
