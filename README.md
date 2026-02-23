# 社交媒体分析平台 (Social Analytics)

社交媒体分析平台是一款面向企业和品牌的舆情监控分析系统，通过对社交媒体、新闻网站、论坛等平台的公开信息进行实时采集、智能分析和可视化展示，帮助用户及时掌握舆论动态、洞察消费者情绪、预防公关危机。

## 技术栈

### 后端

- **框架**: FastAPI
- **数据库**: SQLite
- **数据处理**: Python

### 前端

- **框架**: Vue 3
- **状态管理**: Pinia
- **UI 组件库**: Element Plus
- **可视化**: ECharts
- **构建工具**: Vite
- **HTTP 客户端**: Axios

## 功能列表

### 核心功能

| 功能 | 说明 |
|-----|------|
| 仪表盘 | 展示总声量、情感倾向、热度趋势、预警统计等核心指标 |
| 舆情列表 | 支持筛选（情感类型、来源）和分页的舆情信息展示 |
| 关键词监控 | 关键词词库管理，支持分组和频率统计 |
| 情感分析 | 基于关键词规则的正/负/中情感分析 |
| 报告生成 | 自动生成舆情分析报告，支持导出 |
| 词云数据 | 提供词云可视化所需的热词数据 |

### 数据来源

支持以下平台的数据采集（Demo 模式使用模拟数据）：

- 微博
- 知乎
- 新闻网站
- 小红书
- 抖音

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 18+
- npm 或 yarn

### 安装与运行

#### 1. 克隆项目

```bash
cd /home/tby/.openclaw/workspace/social-analytics
```

#### 2. 后端 setup

```bash
cd backend

# 创建虚拟环境（可选）
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 复制环境变量配置
cp .env.example .env
```

#### 3. 启动后端

```bash
python main.py
# 或
uvicorn main:app --host 0.0.0.0 --port 8000
```

后端服务将在 http://localhost:8000 启动

#### 4. 前端 setup

```bash
cd frontend

# 安装依赖
npm install

# 复制环境变量配置
cp .env.example .env.local
```

#### 5. 启动前端

```bash
# 开发模式
npm run dev
```

前端应用将在 http://localhost:5173 启动

## 环境变量配置

### 后端 (.env)

| 变量名 | 说明 | 默认值 |
|-------|------|-------|
| `ALLOWED_ORIGINS` | CORS 允许的跨域来源，多个用逗号分隔 | 空（禁止所有跨域） |

配置示例：

```bash
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

### 前端 (.env.local)

| 变量名 | 说明 | 默认值 |
|-------|------|-------|
| `VITE_API_BASE_URL` | API 基础地址 | http://localhost:8000/api |

配置示例：

```bash
VITE_API_BASE_URL=http://localhost:8000/api
```

## API 接口文档

### 基础信息

- 基础 URL: `http://localhost:8000`
- 所有 API 返回 JSON 格式

### 端点列表

#### 1. 根路径

```
GET /
```

返回：

```json
{
  "message": "Social Analytics API",
  "version": "1.0.0"
}
```

#### 2. 仪表盘数据

```
GET /api/dashboard
```

返回：

```json
{
  "total_posts": 50,
  "positive_count": 20,
  "neutral_count": 15,
  "negative_count": 15,
  "positive_ratio": 40.0,
  "trend": 5.2,
  "top_keywords": [
    {"word": "品牌", "frequency": 100},
    {"word": "产品", "frequency": 95}
  ],
  "recent_posts": [
    {
      "id": 1,
      "title": "某品牌新品发布获用户好评",
      "source": "微博",
      "sentiment": "positive",
      "likes": 1234,
      "comments": 56,
      "created_at": "2026-02-23 10:30:00"
    }
  ],
  "sentiment_trend": [
    {"date": "2026-02-17", "sentiment": "positive", "count": 5},
    {"date": "2026-02-17", "sentiment": "negative", "count": 2}
  ]
}
```

#### 3. 舆情列表

```
GET /api/posts
```

查询参数：

| 参数 | 类型 | 说明 |
|-----|------|------|
| `sentiment` | string | 筛选情感类型 (positive/neutral/negative) |
| `source` | string | 筛选来源 |
| `page` | int | 页码，默认 1 |
| `page_size` | int | 每页数量，默认 20 |

返回：`Post[]`

```json
[
  {
    "id": 1,
    "title": "某品牌新品发布获用户好评",
    "content": "某品牌新品发布获用户好评的详细内容...",
    "source": "微博",
    "sentiment": "positive",
    "sentiment_score": 0.85,
    "keywords": "品牌,新品,好评",
    "likes": 1234,
    "comments": 56,
    "shares": 10,
    "created_at": "2026-02-23 10:30:00",
    "collected_at": "2026-02-23 10:30:00"
  }
]
```

#### 4. 舆情详情

```
GET /api/posts/{post_id}
```

返回：`Post`

#### 5. 手动采集数据

```
POST /api/collect
```

返回：

```json
{
  "message": "数据采集完成",
  "count": 5
}
```

#### 6. 关键词列表

```
GET /api/keywords
```

返回：`Keyword[]`

```json
[
  {"word": "品牌", "category": "品牌类", "frequency": 100},
  {"word": "产品", "category": "产品类", "frequency": 95}
]
```

#### 7. 添加关键词

```
POST /api/keywords?word=关键词&category=分类
```

返回：

```json
{"message": "关键词添加成功"}
```

#### 8. 情感分析

```
GET /api/sentiment/analyze?text=要分析的文字
```

返回：

```json
{
  "text": "要分析的文字",
  "sentiment": "positive",
  "score": 0.7
}
```

#### 9. 报告列表

```
GET /api/reports
```

返回：`Report[]`

```json
[
  {
    "id": 1,
    "title": "日报 - 2026-02-23",
    "type": "daily",
    "content": "# 日报...\n",
    "created_at": "2026-02-23 18:00:00"
  }
]
```

#### 10. 生成报告

```
POST /api/reports?title=报告标题&report_type=daily
```

返回：

```json
{
  "message": "报告生成成功",
  "id": 1
}
```

#### 11. 导出报告

```
GET /api/reports/{report_id}/export
```

返回：文本文件下载

#### 12. 词云数据

```
GET /api/wordcloud
```

返回：

```json
[
  {"name": "品牌", "value": 100},
  {"name": "产品", "value": 95}
]
```

## 项目结构

```
social-analytics/
├── backend/
│   ├── main.py          # 后端主程序
│   ├── requirements.txt # Python 依赖
│   ├── .env             # 环境变量
│   ├── .env.example     # 环境变量示例
│   ├── social_analytics.db  # SQLite 数据库
│   └── reports/         # 生成的报告文件
├── frontend/
│   ├── src/             # 源代码
│   ├── public/          # 静态资源
│   ├── package.json     # Node 依赖
│   ├── vite.config.js  # Vite 配置
│   └── .env.example    # 环境变量示例
├── PRD.md               # 产品需求文档
└── README.md            # 本文档
```

## 注意事项

1. **Demo 模式**: 当前版本为 MVP Demo 版本，使用模拟数据
2. **数据库**: 使用 SQLite，数据存储在 `backend/social_analytics.db`
3. **CORS**: 生产环境请正确配置 `ALLOWED_ORIGINS` 环境变量

## 许可证

MIT License
