import streamlit as st
import pandas as pd
import hashlib
from langchain_community.vectorstores import FAISS
from langchain.schema import Document

# 引入工具库
from utils.rag_utils import (
    get_embeddings,
    get_relevant_docs,
    call_ai_service
)

# 初始化session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "cross_field" not in st.session_state:
    st.session_state.cross_field = ""
if "uploaded_data" not in st.session_state:
    st.session_state.uploaded_data = None
if "db" not in st.session_state:
    st.session_state.db = None
if "embeddings" not in st.session_state:
    st.session_state.embeddings = None
if "file_hash" not in st.session_state:
    st.session_state.file_hash = None

st.set_page_config(page_title="领域文献RAG (API版)", layout="wide")

# ================= 侧边栏 =================
with st.sidebar:
    st.header("🔗 系统状态")
    # 测试后端连接
    if st.button("测试后端连接"):
        with st.spinner("正在呼叫后端..."):
            res = call_ai_service("Ping")
            if "❌" in res:
                st.error(res)
            else:
                st.success("✅ 后端连接正常！")

    st.divider()

    uploaded_file = st.file_uploader("📂 上传 CSV 文件", type=["csv"])
    max_docs = st.slider("最大检索数", 1, 10, 5)

    st.divider()
    st.session_state.cross_field = st.text_input("交叉领域", st.session_state.cross_field)
    if uploaded_file and st.session_state.cross_field:
        if st.button("📊 前往研报分析"):
            st.switch_page("pages/研报分析.py")

# ================= 主页面 =================
st.title("📖 领域文献 RAG (前后端分离版)")

# 1. 构建/加载文献数据库
if uploaded_file:
    file_content = uploaded_file.getvalue()
    current_file_hash = hashlib.md5(file_content).hexdigest()

    if current_file_hash != st.session_state.file_hash:
        try:
            df = pd.read_csv(uploaded_file, encoding="gbk")
        except:
            df = pd.read_csv(uploaded_file, encoding="utf-8")

        st.success(f"✅ 加载成功，共 {len(df)} 条文献")

        with st.spinner("正在前端构建向量索引（包含AI元数据）..."):
            documents = []
            for _, row in df.iterrows():
                # A. 构建丰富的内容文本（供研报分析页面解析用）
                # 注意：这里的格式（"字段：值"）必须严格对应研报分析页面的解析逻辑
                text = (
                    f"标题：{row.get('Article Title', '无标题')}\n"
                    f"作者：{row.get('Authors', '未知')}\n"
                    f"摘要：{row.get('Abstract', '无摘要')}\n"
                    f"年份：{row.get('Publication Year', '未知')}\n"
                    f"来源：{row.get('Source Title', '未知')}\n"
                    f"引用次数：{row.get('Times Cited, WoS Core', 0)}\n"
                    # --- AI 提取的增强字段 ---
                    f"应用领域：{row.get('application_domain', '[]')}\n"
                    f"方法类型：{row.get('method_type', '[]')}\n"
                    f"研究类型：{row.get('research_type', '')}\n"
                    f"研究目的：{row.get('research_purpose', '[]')}"
                )

                # B. 构建丰富的元数据（供排序和引用展示用）
                meta = {
                    "title": row.get('Article Title', 'Unknown'),
                    "authors": row.get('Authors', 'Unknown'),
                    # 确保年份和引用数是数字，方便排序
                    "year": int(row.get('Publication Year', 0)) if pd.notna(row.get('Publication Year')) else 0,
                    "citations": int(row.get('Times Cited, WoS Core', 0)) if pd.notna(
                        row.get('Times Cited, WoS Core')) else 0,
                    "source": row.get('Source Title', 'Unknown')
                }

                doc = Document(page_content=text, metadata=meta)
                documents.append(doc)

            if st.session_state.embeddings is None:
                st.session_state.embeddings = get_embeddings()

            st.session_state.db = FAISS.from_documents(documents, st.session_state.embeddings)
            st.session_state.uploaded_data = df
            st.session_state.file_hash = current_file_hash
            st.session_state.chat_history = []
            st.success("🎉 向量库构建完成！现在研报分析可以读取到完整数据了。")

# 2. 聊天界面
for chat in st.session_state.chat_history:
    with st.chat_message("user"):
        st.markdown(chat["question"])
    with st.chat_message("assistant"):
        st.markdown(chat["answer"])
        if chat["sources"]:
            with st.expander("参考来源"):
                for doc, score in chat["sources"]:
                    st.markdown(f"- **{doc.metadata.get('title')}** (Score: {score:.2f})")

# 3. 提问逻辑
user_input = st.chat_input("请输入问题...")

if user_input:
    if st.session_state.db is None:
        st.error("请先上传文件！")
    else:
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.spinner("🔍 检索中..."):
            relevant_docs = get_relevant_docs(user_input, st.session_state.db, max_docs=max_docs)

        # 构造 Prompt
        context_str = "\n\n".join([f"文献{i + 1}: {d.page_content}" for i, (d, s) in enumerate(relevant_docs)])
        full_prompt = f"""
你是一个学术助手。请根据以下文献回答问题：

{context_str}

用户问题：{user_input}
"""

        # 调用后端 API
        with st.chat_message("assistant"):
            with st.spinner("📡 正在请求后端 API 计算..."):
                answer = call_ai_service(full_prompt)

                st.markdown(answer)
                if relevant_docs:
                    with st.expander("参考来源"):
                        for doc, score in relevant_docs:
                            # 这里现在可以显示更多元数据了
                            title = doc.metadata.get('title', '无标题')
                            year = doc.metadata.get('year', 'N/A')
                            st.markdown(f"- **{title}** ({year}) | 相关度: {score:.2f}")

        # 保存历史
        st.session_state.chat_history.append({
            "question": user_input,
            "answer": answer,
            "sources": relevant_docs
        })