import streamlit as st
import pdfplumber
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

# ================= 关键修改：引入 call_ai_service =================
from utils.rag_utils import get_embeddings, call_ai_service

# 页面配置
st.set_page_config(page_title="PDF 文献精读 (API版)", layout="wide")
st.title("📄 PDF 文献智能问答 (前后端分离版)")

# 注入自定义 CSS (保持之前的优化)
st.markdown("""
<style>
    .stChatMessage { padding-bottom: 1rem; }
    .block-container { padding-bottom: 5rem; }
</style>
""", unsafe_allow_html=True)

# 初始化 Session State
if "pdf_chat_history" not in st.session_state:
    st.session_state.pdf_chat_history = []
if "pdf_vector_store" not in st.session_state:
    st.session_state.pdf_vector_store = None
if "current_pdf_name" not in st.session_state:
    st.session_state.current_pdf_name = None
if "pdf_global_context" not in st.session_state:
    st.session_state.pdf_global_context = ""


# ================= PDF 处理逻辑 (前端执行) =================
@st.cache_resource
def process_pdf_advanced(file_content, file_name):
    """
    1. 提取全文用于向量检索
    2. 额外提取首尾页作为全局上下文(Global Context)
    """
    import io
    text_content = []
    full_text_list = []

    with pdfplumber.open(io.BytesIO(file_content)) as pdf:
        total_pages = len(pdf.pages)
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text_content.append((page_text, i + 1))
                full_text_list.append(page_text)

    if not text_content:
        return None, None

    # 构建向量库 (依然在前端做，因为文件在前端)
    documents = []
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=200,
        separators=["\n\n", "\n", "。", "！", "？", " ", ""]
    )

    for page_text, page_num in text_content:
        chunks = text_splitter.split_text(page_text)
        for chunk in chunks:
            documents.append(Document(
                page_content=chunk,
                metadata={"source": file_name, "page": page_num}
            ))

    embeddings = get_embeddings()
    db = FAISS.from_documents(documents, embeddings)

    # 构建全局上下文
    header_text = "\n".join(full_text_list[:2])
    if total_pages > 4:
        footer_text = "\n".join(full_text_list[-2:])
    else:
        footer_text = ""

    global_context = f"""
    【文献开头部分 (Abstract/Intro)】:
    {header_text}
    ... (中间内容省略) ...
    【文献结尾部分 (Conclusion/Discussion)】:
    {footer_text}
    """
    return db, global_context


# ================= 侧边栏 =================
with st.sidebar:
    uploaded_pdf = st.file_uploader("📂 上传一篇 PDF 文献", type=["pdf"])

    if uploaded_pdf:
        if st.session_state.current_pdf_name != uploaded_pdf.name:
            with st.spinner("🔄 正在进行深度结构化解析..."):
                try:
                    db, global_ctx = process_pdf_advanced(uploaded_pdf.getvalue(), uploaded_pdf.name)
                    if db:
                        st.session_state.pdf_vector_store = db
                        st.session_state.pdf_global_context = global_ctx
                        st.session_state.current_pdf_name = uploaded_pdf.name
                        st.session_state.pdf_chat_history = []
                        st.success(f"✅ 解析完成！已提取首尾核心章节 + {db.index.ntotal} 个细节片段")
                    else:
                        st.error("❌ 无法提取文本，可能是扫描件。")
                except Exception as e:
                    st.error(f"解析出错: {e}")

    if st.button("🗑️ 清空对话历史"):
        st.session_state.pdf_chat_history = []
        st.rerun()

# ================= 主界面 =================
if st.session_state.pdf_vector_store:
    # 1. 预设问题
    st.markdown("### 🤖 快速提问")
    col1, col2, col3 = st.columns(3)
    preset_q = None
    if col1.button("这篇文献主要讲了什么？"):
        preset_q = "这篇文献主要讲了什么？请结合摘要和结论做总结。"
    if col2.button("研究结论是什么？"):
        preset_q = "这篇文献的研究结论是什么？请详细列出。"
    if col3.button("使用了什么研究方法？"):
        preset_q = "这篇文献使用了什么研究方法？实验是如何设计的？"

    # 2. 渲染历史对话
    for chat in st.session_state.pdf_chat_history:
        with st.chat_message("user"):
            st.markdown(chat["question"])
        with st.chat_message("assistant"):
            st.markdown(chat["answer"])
            if chat["sources"]:
                with st.expander("🔍 细节来源 (中间章节)"):
                    for doc in chat["sources"]:
                        page_num = doc.metadata.get('page', '未知')
                        st.markdown(f"**[P{page_num}]**: {doc.page_content[:150]}...")

    # 3. 处理用户输入
    user_input = st.chat_input("请输入问题...")
    final_query = user_input if user_input else preset_q

    if final_query:
        with st.chat_message("user"):
            st.markdown(final_query)

        with st.chat_message("assistant"):
            with st.spinner("☁️ 正在请求后端 API 进行思考..."):
                try:
                    # 1. 前端检索 (依然在前端做)
                    docs = st.session_state.pdf_vector_store.similarity_search(final_query, k=4)

                    # 2. 拼接 Context
                    retrieved_context = "\n\n".join([
                        f"--- 片段 (第{d.metadata.get('page')}页) ---\n{d.page_content}"
                        for d in docs
                    ])

                    # 3. 构造完整 Prompt
                    final_prompt = f"""
你是一个专业的学术助手。请基于以下提供的文献内容回答用户问题。

资料 1：【全局概览】(文献的开头和结尾)
{st.session_state.pdf_global_context}

资料 2：【检索细节】(文献中间章节的相关片段)
{retrieved_context}

用户问题：{final_query}

要求：优先依据【全局概览】总结主旨，依据【检索细节】补充数据。请用中文回答。
"""
                    # 4. 【关键修改】调用后端 API
                    response = call_ai_service(final_prompt)

                    # 5. 显示回答
                    st.markdown(response)

                    # 6. 显示来源
                    if docs:
                        with st.expander("🔍 细节来源 (中间章节)"):
                            for doc in docs:
                                st.markdown(f"**[P{doc.metadata.get('page')}]**: {doc.page_content[:150]}...")

                    # 7. 保存历史
                    st.session_state.pdf_chat_history.append({
                        "question": final_query,
                        "answer": response,
                        "sources": docs
                    })

                except Exception as e:
                    st.error(f"发生错误: {str(e)}")
else:
    st.info("👈 请在左侧上传 PDF 文件以开始")