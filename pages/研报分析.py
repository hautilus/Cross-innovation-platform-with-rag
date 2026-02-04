import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import requests
from datetime import datetime
from streamlit_option_menu import option_menu
import os

# 引入工具库 (主要用 call_ai_service 来做文本生成)
from utils.rag_utils import call_ai_service

# 配置页面
st.set_page_config(page_title="研报分析 (SQL版)", layout="wide")
st.title("📊 研报分析页面 (SQL + API版)")

# 定义后端地址 (与 utils/rag_utils.py 保持一致)
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# ================= 1. 新增：从后端获取统计数据的函数 =================
def fetch_dashboard_data():
    """调用 FastAPI 的 /analytics/dashboard 接口获取统计数据"""
    try:
        response = requests.get(f"{BACKEND_URL}/analytics/dashboard", timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"无法获取数据: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"连接后端失败: {e}")
        return None


# ================= 2. 侧边栏 =================
with st.sidebar:
    if "cross_field" in st.session_state and st.session_state.cross_field:
        st.info(f"🔍 当前交叉领域：**{st.session_state.cross_field}**")
        cross_field = st.session_state.cross_field
    else:
        cross_field = st.text_input("请输入交叉领域 (例如 Deep Learning)", "AI Technology")
        st.session_state.cross_field = cross_field

    selected = option_menu(
        menu_title="研报章节",
        options=["成果量化统计", "技术机会发现", "瓶颈与挑战"],
        icons=["graph-up-arrow", "lightbulb", "exclamation-triangle"],
        menu_icon="file-earmark-text",
        default_index=0,
    )

# ================= 3. 主内容：成果量化统计 =================
if selected == "成果量化统计":
    # --- 核心修改：不再本地计算，而是调用 API ---
    with st.spinner("正在从数据库加载统计信息..."):
        data = fetch_dashboard_data()

    if data:
        # A. 顶部指标卡
        col1, col2, col3 = st.columns([2, 1, 1])
        col1.markdown(f"### 📈 {cross_field} 领域文献概览")
        col2.metric("📚 文献总量", f"{data['total_docs']} 篇")
        col3.metric("🔥 总引用数", f"{data['total_citations']} 次")

        st.divider()

        # B. 高被引文献 (从 API 返回的 top_papers 解析)
        st.subheader("🏆 高被引文献 Top 5")
        for doc in data['top_papers']:
            with st.expander(f"📄 {doc['title']} (引用: {doc['citations']})"):
                st.markdown(f"**作者**: {doc['authors']} | **年份**: {doc['year']} | **来源**: {doc['source']}")

        st.divider()

        # C. 可视化图表
        col_v1, col_v2 = st.columns(2)

        # 图表 1: 领域分布 (饼图)
        with col_v1:
            if data['domains']:
                # 把 API 返回的字典转为 DataFrame
                df_domains = pd.DataFrame(list(data['domains'].items()), columns=['Domain', 'Count'])
                fig_pie = px.pie(df_domains, values='Count', names='Domain', title='应用领域分布')
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("暂无领域数据")

        # 图表 2: 引用趋势 (折线图)
        with col_v2:
            if data['citations_by_year']:
                # 把 API 返回的字典转为 DataFrame 并按年份排序
                df_trend = pd.DataFrame(list(data['citations_by_year'].items()), columns=['Year', 'Citations'])
                df_trend['Year'] = df_trend['Year'].astype(int)
                df_trend = df_trend.sort_values('Year')

                fig_line = go.Figure()
                fig_line.add_trace(go.Scatter(
                    x=df_trend['Year'], y=df_trend['Citations'],
                    mode='lines+markers', name='年度引用'
                ))
                fig_line.update_layout(title='年度引文影响力趋势', xaxis_title='年份', yaxis_title='引用数')
                st.plotly_chart(fig_line, use_container_width=True)
            else:
                st.info("暂无趋势数据")

        # 图表 3: 研究方法 (热力图/条形图)
        st.subheader("🛠️ 常用研究方法")
        if data['methods']:
            df_methods = pd.DataFrame(list(data['methods'].items()), columns=['Method', 'Count'])
            df_methods = df_methods.sort_values('Count', ascending=False).head(10)
            st.bar_chart(df_methods.set_index('Method'))

        # D. AI 趋势解读 (这一步依然调用 RAG API)
        st.divider()
        st.markdown("### 🤖 AI 趋势深度解读")
        if st.button("生成趋势分析报告"):
            with st.spinner('☁️ 正在请求后端 AI 分析...'):
                # 构造 Prompt，把 Top 5 文献信息喂给 AI
                top_docs_text = "\n".join([f"- {p['title']} ({p['year']})" for p in data['top_papers']])
                prompt = f"""
                基于以下该领域的高被引文献，分析 {cross_field} 的研究演进趋势：
                {top_docs_text}

                请从技术演进、应用场景变化两个维度进行简要分析。
                """
                analysis = call_ai_service(prompt)
                st.markdown(analysis)

# ================= 4. 其他章节 (技术机会 / 瓶颈) =================
# 这些部分主要依赖 AI 生成，逻辑比较简单，我们保持用 call_ai_service
elif selected == "技术机会发现":
    st.title(f"💡 {cross_field} 创新机会发现")
    if st.button("开始挖掘"):
        with st.spinner('☁️ 云端大脑正在思考...'):
            prompt = f"作为技术战略专家，请分析 {cross_field} 交叉领域的3个潜在技术突破方向，每个方向包含：技术路线、预期效益。"
            res = call_ai_service(prompt)
            st.markdown(res)

elif selected == "瓶颈与挑战":
    st.title(f"⚠️ {cross_field} 研究瓶颈")
    if st.button("分析当前瓶颈"):
        with st.spinner('☁️ 云端大脑正在分析...'):
            prompt = f"作为技术专家，请分析 {cross_field} 领域当前面临的3个主要技术瓶颈及可能的解决思路。"
            res = call_ai_service(prompt)
            st.markdown(res)