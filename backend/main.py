from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
import ast
from collections import defaultdict

# 引入项目模块
from backend.rag_core import simple_chat
from backend.schemas import ChatRequest, ChatResponse, StatsResponse, PaperInfo
from backend.database import get_db, engine, Base
from backend.models import Literature

# 确保表已创建 (虽然 init_db 跑过了，但加这行更保险)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cross-Innovation RAG API", version="2.0")


# ================= 1. 基础接口 =================
@app.get("/")
def read_root():
    return {"status": "Backend is running", "database": "SQLite connected"}


# ================= 2. 聊天接口 (AI 能力) =================
@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    try:
        answer_text = simple_chat(request.query, request.context)
        return ChatResponse(answer=answer_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ================= 3. 研报分析接口 (SQL 能力) =================
@app.get("/analytics/dashboard", response_model=StatsResponse)
def get_analytics_dashboard(db: Session = Depends(get_db)):
    """
    使用 SQL 聚合函数直接从数据库计算统计指标
    替代了原来 Pandas 在内存中计算的逻辑
    """
    try:
        # 1. SQL: SELECT COUNT(*) FROM literatures
        total_docs = db.query(Literature).count()

        # 2. SQL: SELECT SUM(citations) FROM literatures
        # func.sum 返回的是 Decimal 或 None，需要处理空值
        total_citations = db.query(func.sum(Literature.citations)).scalar() or 0

        # 3. SQL: SELECT year, SUM(citations) FROM literatures GROUP BY year
        # 这段代码展示了 GROUP BY 的能力
        year_stats = db.query(
            Literature.year,
            func.sum(Literature.citations)
        ).group_by(Literature.year).all()

        # 转换为字典格式 {2023: 100, 2024: 150}
        citations_by_year = {year: int(count) for year, count in year_stats if year}

        # 4. SQL: SELECT * FROM literatures ORDER BY citations DESC LIMIT 5
        # 这段代码展示了 ORDER BY 和 LIMIT 的能力
        top_papers_db = db.query(Literature).order_by(desc(Literature.citations)).limit(5).all()

        top_papers = [
            PaperInfo(
                title=p.title,
                authors=p.authors,
                year=p.year,
                citations=p.citations,
                source=p.source
            ) for p in top_papers_db
        ]

        # 5. 处理复杂字段 (领域/方法)
        # 由于 SQLite 不支持直接解析数组字符串，我们需要取出来在 Python 里解析
        # 这里的优化点：只取需要的列，而不是 SELECT *，节省内存
        metadata_rows = db.query(Literature.application_domain, Literature.method_type).all()

        domains_counter = defaultdict(int)
        methods_counter = defaultdict(int)

        def safe_parse_list(text):
            try:
                return ast.literal_eval(text) if text else []
            except:
                return []

        for row in metadata_rows:
            # 统计领域
            d_list = safe_parse_list(row.application_domain)
            for d in d_list:
                domains_counter[d] += 1

            # 统计方法
            m_list = safe_parse_list(row.method_type)
            for m in m_list:
                methods_counter[m] += 1

        return StatsResponse(
            total_docs=total_docs,
            total_citations=int(total_citations),
            citations_by_year=citations_by_year,
            domains=dict(domains_counter),
            methods=dict(methods_counter),
            top_papers=top_papers
        )

    except Exception as e:
        print(f"Database Error: {e}")
        raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")