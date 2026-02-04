import streamlit as st
import requests  # 新增：用于发HTTP请求
import ast
from langchain_community.embeddings import DashScopeEmbeddings
import os

# ================= 1. 获取 Embeddings (前端仍需保留) =================
# 注意：前端还需要 Embeddings 是因为 CSV 上传后，向量化是在前端完成的（暂时不改动这部分，太复杂）
# 前端依然直接读取 secrets.toml，保持现有逻辑不动
try:
    DASHSCOPE_API_KEY = st.secrets["dashscope"]["api_key"]
except Exception:
    # 如果没配置 secrets，这里只是为了防止报错，实际后面会用 API 调用
    DASHSCOPE_API_KEY = ""


@st.cache_resource
def get_embeddings():
    """获取向量模型（用于前端构建 FAISS 索引）"""
    if not DASHSCOPE_API_KEY:
        st.error("❌ 前端未配置 API Key，无法构建向量库。")
        st.stop()
    return DashScopeEmbeddings(
        model="text-embedding-v1",
        dashscope_api_key=DASHSCOPE_API_KEY
    )


# ================= 2. 新增：后端 API 调用函数 (核心修改) =================

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

def call_ai_service(prompt: str):
    """
    不再本地调用 LLM，而是发请求给 FastAPI 后端
    """
    try:
        # 构造请求数据
        payload = {
            "query": prompt,
            "context": ""  # 我们把完整 Prompt 拼好传给 query，context 留空即可
        }

        # 发送 POST 请求
        response = requests.post(f"{BACKEND_URL}/chat", json=payload, timeout=60)

        # 处理响应
        if response.status_code == 200:
            return response.json()["answer"]
        else:
            return f"⚠️ 后端报错: {response.status_code} - {response.text}"

    except requests.exceptions.ConnectionError:
        return "❌ 无法连接到后端服务器。请确认你是否在终端运行了 'uvicorn backend.main:app --reload'？"
    except Exception as e:
        return f"❌ 调用失败: {str(e)}"


# ================= 3. 保留原有辅助函数 =================

def get_relevant_docs(query, db, min_relevance=0.3, max_docs=5):
    """(保留不变) 本地 FAISS 检索"""
    if not db:
        return []

    # 简单的检索逻辑
    try:
        # 这里为了简化，不再调用翻译 API，直接检索
        docs_and_scores = db.similarity_search_with_score(query, k=max_docs)
    except Exception as e:
        st.error(f"检索出错: {e}")
        return []

    return docs_and_scores  # 直接返回结果，不设阈值过滤，交给大模型判断


def safe_eval_list(text_str):
    """(保留不变)"""
    try:
        if isinstance(text_str, list):
            return text_str
        return ast.literal_eval(text_str)
    except:
        return []