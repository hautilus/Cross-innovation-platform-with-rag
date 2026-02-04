import os
from dotenv import load_dotenv
from langchain_community.chat_models import ChatOpenAI
from langchain_community.embeddings import DashScopeEmbeddings

# 加载 .env 里的环境变量
load_dotenv()
API_KEY = os.getenv("DASHSCOPE_API_KEY")


def get_embeddings():
    """获取向量模型"""
    return DashScopeEmbeddings(
        model="text-embedding-v1",
        dashscope_api_key=API_KEY
    )


def get_llm(model_name="qwen-turbo", temperature=0.7):
    """获取大语言模型"""
    return ChatOpenAI(
        openai_api_key=API_KEY,
        openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model_name=model_name,
        temperature=temperature
    )


# 简单的问答逻辑
def simple_chat(query: str, context: str = ""):
    llm = get_llm(model_name="qwen-max")

    if context:
        prompt = f"基于以下背景信息回答问题：\n{context}\n\n问题：{query}"
    else:
        prompt = query

    response = llm.predict(prompt)
    return response