from pydantic import BaseModel
from typing import List, Dict, Optional

# --- 聊天相关 (保持不变) ---
class ChatRequest(BaseModel):
    query: str
    context: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str

# --- 新增：研报分析相关 ---

# 单篇文献的基础信息
class PaperInfo(BaseModel):
    title: str
    authors: str
    year: int
    citations: int
    source: str

# 完整的统计看板数据
class StatsResponse(BaseModel):
    total_docs: int                  # 总文献数
    total_citations: int             # 总引用数
    citations_by_year: Dict[int, int] # 年份: 引用数 (用于画折线图)
    domains: Dict[str, int]          # 领域: 数量 (用于画饼图)
    methods: Dict[str, int]          # 方法: 数量 (用于画热力图)
    top_papers: List[PaperInfo]      # 引用最高的 Top5 文献