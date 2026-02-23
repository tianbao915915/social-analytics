"""
社交媒体分析平台 - 后端 API
MVP 版本
"""
import random
import sqlite3
from datetime import datetime, timedelta
from typing import List, Optional
from contextlib import contextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import re
import html
import os
import logging

# XSS 过滤函数
def sanitize_input(text: str) -> str:
    """对用户输入进行 XSS 过滤"""
    if not text:
        return text
    # 转义 HTML 特殊字符
    text = html.escape(text)
    # 移除 script 标签
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    # 移除 on* 事件属性
    text = re.sub(r'\s+on\w+\s*=\s*["\'].*?["\']', '', text, flags=re.IGNORECASE)
    return text.strip()


# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

# 数据库配置
DB_PATH = os.path.join(os.path.dirname(__file__), "social_analytics.db")

# CORS 允许的来源（从环境变量读取，逗号分隔）
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "").split(",") if os.getenv("ALLOWED_ORIGINS") else []

app = FastAPI(title="Social Analytics API", version="1.0.0")


# 全局异常处理器 - 捕获未处理的异常，防止返回 500
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误，请稍后重试"}
    )


class DynamicCORSMiddleware(BaseHTTPMiddleware):
    """动态 CORS 中间件 - 根据环境变量配置允许的来源"""
    
    async def dispatch(self, request: Request, call_next):
        origin = request.headers.get("origin")
        
        # 检查 Origin 是否在允许列表中
        if ALLOWED_ORIGINS and origin in ALLOWED_ORIGINS:
            response = await call_next(request)
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Allow-Methods"] = "*"
            response.headers["Access-Control-Allow-Headers"] = "*"
            return response
        elif not ALLOWED_ORIGINS:
            # 如果没有配置允许列表，拒绝所有跨域请求
            response = await call_next(request)
            return response
        else:
            # Origin 不在允许列表中
            response = await call_next(request)
            return response


app.add_middleware(DynamicCORSMiddleware)


# ========== 数据库工具 ==========
@contextmanager
def get_db():
    """数据库连接上下文管理器"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """初始化数据库"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 舆情数据表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                sentiment_score REAL DEFAULT 0,
                keywords TEXT,
                likes INTEGER DEFAULT 0,
                comments INTEGER DEFAULT 0,
                shares INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                collected_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 关键词词库表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL UNIQUE,
                category TEXT,
                frequency INTEGER DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 报告表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                type TEXT NOT NULL,
                content TEXT,
                file_path TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()


# ========== 数据模型 ==========
class Post(BaseModel):
    id: int
    title: str
    content: str
    source: str
    sentiment: str
    sentiment_score: float
    keywords: Optional[str]
    likes: int
    comments: int
    shares: int
    created_at: str
    collected_at: str


class DashboardStats(BaseModel):
    total_posts: int
    positive_count: int
    neutral_count: int
    negative_count: int
    positive_ratio: float
    trend: float
    top_keywords: List[dict]
    recent_posts: List[dict]
    sentiment_trend: List[dict]


class Keyword(BaseModel):
    word: str
    category: Optional[str] = None
    frequency: int


class Report(BaseModel):
    id: int
    title: str
    type: str
    content: Optional[str]
    created_at: str


# ========== 模拟数据生成器 ==========
def generate_demo_data():
    """生成模拟数据（Demo模式）"""
    sources = ["微博", "知乎", "新闻网站", "小红书", "抖音"]
    sentiments = ["positive", "neutral", "negative"]
    
    # 预设的舆情内容
    demo_contents = [
        ("某品牌新品发布获用户好评", "positive", "品牌,新品,好评"),
        ("产品质量问题引用户投诉", "negative", "质量,投诉,问题"),
        ("行业最新政策解读", "neutral", "政策,行业,解读"),
        ("用户分享使用体验", "positive", "体验,分享,用户"),
        ("价格调整引发讨论", "neutral", "价格,讨论,调整"),
        ("竞争对手动态分析", "neutral", "竞争,分析,动态"),
        ("售后服务满意度调查", "positive", "服务,满意,调查"),
        ("产品创新获行业认可", "positive", "创新,认可,行业"),
        ("市场传言需要澄清", "negative", "传言,澄清,市场"),
        ("财报发布业绩增长", "positive", "财报,增长,业绩"),
        ("用户建议被官方采纳", "positive", "建议,采纳,用户"),
        ("负面舆情发酵中", "negative", "负面,发酵,危机"),
        ("新品上市热度攀升", "positive", "新品,热度,上市"),
        ("促销活动用户参与积极", "positive", "促销,活动,参与"),
        ("行业峰会参会感想", "neutral", "峰会,参会,感想"),
    ]
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 检查是否已有数据
        cursor.execute("SELECT COUNT(*) FROM posts")
        if cursor.fetchone()[0] > 0:
            return
        
        # 生成最近7天的数据
        now = datetime.now()
        for i in range(50):
            title, sentiment, keywords = random.choice(demo_contents)
            source = random.choice(sources)
            created_at = now - timedelta(hours=random.randint(0, 168))
            
            sentiment_score = random.uniform(0.6, 1.0) if sentiment == "positive" else \
                             random.uniform(0.4, 0.6) if sentiment == "neutral" else \
                             random.uniform(0.0, 0.4)
            
            cursor.execute("""
                INSERT INTO posts (title, content, source, sentiment, sentiment_score, keywords, 
                                  likes, comments, shares, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, f"{title}的详细内容...", source, sentiment, sentiment_score, keywords,
                  random.randint(10, 10000), random.randint(5, 500), random.randint(1, 100),
                  created_at.strftime("%Y-%m-%d %H:%M:%S")))
        
        # 初始化关键词
        keywords = [
            ("品牌", "品牌类", 100),
            ("产品", "产品类", 95),
            ("质量", "质量类", 80),
            ("服务", "服务类", 75),
            ("价格", "价格类", 70),
            ("创新", "正面词", 65),
            ("投诉", "负面词", 60),
            ("好评", "正面词", 55),
            ("体验", "体验类", 50),
            ("政策", "政策类", 45),
        ]
        
        for word, category, freq in keywords:
            cursor.execute("INSERT OR IGNORE INTO keywords (word, category, frequency) VALUES (?, ?, ?)",
                         (word, category, freq))
        
        conn.commit()


# ========== API 路由 ==========
@app.on_event("startup")
async def startup_event():
    """启动时初始化数据库和数据"""
    init_db()
    generate_demo_data()


@app.get("/")
async def root():
    return {"message": "Social Analytics API", "version": "1.0.0"}


@app.get("/api/dashboard", response_model=DashboardStats)
async def get_dashboard():
    """获取仪表盘数据"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # 总帖子数
            cursor.execute("SELECT COUNT(*) FROM posts")
            total_posts = cursor.fetchone()[0]
            
            # 各情感数量
            cursor.execute("SELECT sentiment, COUNT(*) FROM posts GROUP BY sentiment")
            sentiment_counts = {row[0]: row[1] for row in cursor.fetchall()}
            positive_count = sentiment_counts.get("positive", 0)
        neutral_count = sentiment_counts.get("neutral", 0)
        negative_count = sentiment_counts.get("negative", 0)
        
        # 正面比例
        positive_ratio = round(positive_count / total_posts * 100, 1) if total_posts > 0 else 0
        
        # 趋势（与昨天对比）
        cursor.execute("""
            SELECT COUNT(*) FROM posts 
            WHERE created_at >= datetime('now', '-1 day')
        """)
        today_count = cursor.fetchone()[0]
        cursor.execute("""
            SELECT COUNT(*) FROM posts 
            WHERE created_at >= datetime('now', '-2 days') 
            AND created_at < datetime('now', '-1 day')
        """)
        yesterday_count = cursor.fetchone()[0]
        trend = round((today_count - yesterday_count) / yesterday_count * 100, 1) if yesterday_count > 0 else 0
        
        # 热门关键词
        cursor.execute("SELECT word, frequency FROM keywords ORDER BY frequency DESC LIMIT 10")
        top_keywords = [{"word": row[0], "frequency": row[1]} for row in cursor.fetchall()]
        
        # 最新舆情
        cursor.execute("""
            SELECT id, title, source, sentiment, likes, comments, created_at 
            FROM posts ORDER BY created_at DESC LIMIT 10
        """)
        recent_posts = []
        for row in cursor.fetchall():
            recent_posts.append({
                "id": row[0],
                "title": row[1],
                "source": row[2],
                "sentiment": row[3],
                "likes": row[4],
                "comments": row[5],
                "created_at": row[6]
            })
        
        # 情感趋势（最近7天）
        cursor.execute("""
            SELECT DATE(created_at) as date, sentiment, COUNT(*) 
            FROM posts 
            WHERE created_at >= datetime('now', '-7 days')
            GROUP BY DATE(created_at), sentiment
            ORDER BY date
        """)
        sentiment_trend = []
        for row in cursor.fetchall():
            sentiment_trend.append({
                "date": row[0],
                "sentiment": row[1],
                "count": row[2]
            })
        
        return DashboardStats(
            total_posts=total_posts,
            positive_count=positive_count,
            neutral_count=neutral_count,
            negative_count=negative_count,
            positive_ratio=positive_ratio,
            trend=trend,
            top_keywords=top_keywords,
            recent_posts=recent_posts,
            sentiment_trend=sentiment_trend
        )
    except Exception as e:
        logger.error(f"Error in get_dashboard: {e}")
        raise HTTPException(status_code=500, detail="获取仪表盘数据失败")


@app.get("/api/posts", response_model=List[Post])
async def get_posts(
    sentiment: Optional[str] = None,
    source: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    """获取舆情列表"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        query = "SELECT * FROM posts WHERE 1=1"
        params = []
        
        if sentiment:
            query += " AND sentiment = ?"
            params.append(sentiment)
        if source:
            query += " AND source = ?"
            params.append(source)
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([page_size, (page - 1) * page_size])
        
        cursor.execute(query, params)
        posts = []
        for row in cursor.fetchall():
            posts.append(Post(
                id=row["id"],
                title=row["title"],
                content=row["content"],
                source=row["source"],
                sentiment=row["sentiment"],
                sentiment_score=row["sentiment_score"],
                keywords=row["keywords"],
                likes=row["likes"],
                comments=row["comments"],
                shares=row["shares"],
                created_at=row["created_at"],
                collected_at=row["collected_at"]
            ))
        
        return posts


@app.get("/api/posts/{post_id}", response_model=Post)
async def get_post(post_id: int):
    """获取单条舆情详情"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Post not found")
        
        return Post(
            id=row["id"],
            title=row["title"],
            content=row["content"],
            source=row["source"],
            sentiment=row["sentiment"],
            sentiment_score=row["sentiment_score"],
            keywords=row["keywords"],
            likes=row["likes"],
            comments=row["comments"],
            shares=row["shares"],
            created_at=row["created_at"],
            collected_at=row["collected_at"]
        )


@app.post("/api/collect")
async def collect_data():
    """手动触发数据采集（Demo模式）"""
    # 在Demo模式下，生成新的模拟数据
    sources = ["微博", "知乎", "新闻网站", "小红书", "抖音"]
    sentiments = ["positive", "neutral", "negative"]
    
    demo_contents = [
        ("某品牌新品发布获用户好评", "positive", "品牌,新品,好评"),
        ("产品质量问题引用户投诉", "negative", "质量,投诉,问题"),
        ("行业最新政策解读", "neutral", "政策,行业,解读"),
        ("用户分享使用体验", "positive", "体验,分享,用户"),
        ("价格调整引发讨论", "neutral", "价格,讨论,调整"),
    ]
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        for _ in range(5):
            title, sentiment, keywords = random.choice(demo_contents)
            source = random.choice(sources)
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            sentiment_score = random.uniform(0.6, 1.0) if sentiment == "positive" else \
                             random.uniform(0.4, 0.6) if sentiment == "neutral" else \
                             random.uniform(0.0, 0.4)
            
            cursor.execute("""
                INSERT INTO posts (title, content, source, sentiment, sentiment_score, keywords, 
                                  likes, comments, shares, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, f"{title}的详细内容...", source, sentiment, sentiment_score, keywords,
                  random.randint(10, 10000), random.randint(5, 500), random.randint(1, 100),
                  created_at))
        
        conn.commit()
    
    return {"message": "数据采集完成", "count": 5}


@app.get("/api/keywords", response_model=List[Keyword])
async def get_keywords():
    """获取关键词列表"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT word, category, frequency FROM keywords ORDER BY frequency DESC")
        keywords = []
        for row in cursor.fetchall():
            keywords.append(Keyword(word=row[0], category=row[1], frequency=row[2]))
        return keywords


@app.post("/api/keywords")
async def add_keyword(word: str, category: str = None):
    """添加关键词（带 XSS 过滤）"""
    # XSS 过滤
    word = sanitize_input(word)
    category = sanitize_input(category) if category else None
    
    # 验证输入
    if not word or len(word) > 50:
        raise HTTPException(status_code=400, detail="关键词无效")
    if category and len(category) > 50:
        raise HTTPException(status_code=400, detail="分类无效")
    
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO keywords (word, category, frequency) VALUES (?, ?, 1)",
                          (word, category))
            conn.commit()
        return {"message": "关键词添加成功"}
    except Exception as e:
        logger.error(f"Error in add_keyword: {e}")
        raise HTTPException(status_code=500, detail="添加关键词失败")


@app.get("/api/sentiment/analyze")
async def analyze_sentiment(text: str):
    """简单的情感分析（基于关键词规则）"""
    positive_words = ["好", "喜欢", "棒", "优秀", "赞", "满意", "好评", "推荐", "喜欢", "开心", "满意"]
    negative_words = ["差", "烂", "糟", "失望", "投诉", "负面", "问题", "垃圾", "讨厌", "差评"]
    
    positive_count = sum(1 for word in positive_words if word in text)
    negative_count = sum(1 for word in negative_words if word in text)
    
    if positive_count > negative_count:
        sentiment = "positive"
        score = min(0.6 + positive_count * 0.1, 1.0)
    elif negative_count > positive_count:
        sentiment = "negative"
        score = max(0.4 - negative_count * 0.1, 0.0)
    else:
        sentiment = "neutral"
        score = 0.5
    
    return {
        "text": text,
        "sentiment": sentiment,
        "score": round(score, 2)
    }


@app.get("/api/reports", response_model=List[Report])
async def get_reports():
    """获取报告列表"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, type, content, created_at FROM reports ORDER BY created_at DESC")
        reports = []
        for row in cursor.fetchall():
            reports.append(Report(
                id=row[0],
                title=row[1],
                type=row[2],
                content=row[3],
                created_at=row[4]
            ))
        return reports


@app.post("/api/reports")
async def create_report(title: str, report_type: str = "daily"):
    """生成报告"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 获取统计数据
        cursor.execute("SELECT COUNT(*) FROM posts")
        total_posts = cursor.fetchone()[0]
        
        cursor.execute("SELECT sentiment, COUNT(*) FROM posts GROUP BY sentiment")
        sentiment_counts = {row[0]: row[1] for row in cursor.fetchall()}
        
        # 生成报告内容
        content = f"""# {title}

## 舆情概览

- 总声量: {total_posts} 条
- 正面: {sentiment_counts.get('positive', 0)} 条
- 中性: {sentiment_counts.get('neutral', 0)} 条
- 负面: {sentiment_counts.get('negative', 0)} 条

## 情感分布

正面占比: {round(sentiment_counts.get('positive', 0) / total_posts * 100, 1) if total_posts > 0 else 0}%
中性占比: {round(sentiment_counts.get('neutral', 0) / total_posts * 100, 1) if total_posts > 0 else 0}%
负面占比: {round(sentiment_counts.get('negative', 0) / total_posts * 100, 1) if total_posts > 0 else 0}%

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        cursor.execute("""
            INSERT INTO reports (title, type, content) VALUES (?, ?, ?)
        """, (title, report_type, content))
        
        conn.commit()
        report_id = cursor.lastrowid
    
    return {"message": "报告生成成功", "id": report_id}


@app.get("/api/reports/{report_id}/export")
async def export_report(report_id: int):
    """导出报告"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT title, content FROM reports WHERE id = ?", (report_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # 生成文本文件
        file_path = os.path.join(os.path.dirname(__file__), "reports", f"report_{report_id}.txt")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(row[1])
        
        return FileResponse(file_path, filename=f"{row[0]}.txt", media_type="text/plain")


@app.get("/api/wordcloud")
async def get_wordcloud_data():
    """获取词云数据"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT word, frequency FROM keywords ORDER BY frequency DESC LIMIT 50")
        
        data = []
        for row in cursor.fetchall():
            data.append({"name": row[0], "value": row[1]})
        
        return data


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
