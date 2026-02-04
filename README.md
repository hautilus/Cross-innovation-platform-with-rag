
# 🚀 Cross-Innovation Platform (跨领域创新文献分析平台)

[English](https://www.google.com/search?q=%23english-documentation) | [中文文档](https://www.google.com/search?q=%23chinese-documentation)

---

<a name="english-documentation"></a>

## 🇬🇧 English Documentation

### 📖 Introduction

The **Cross-Innovation Platform** is a full-stack AI application designed to assist researchers in analyzing academic literature across different domains. By leveraging **Retrieval-Augmented Generation (RAG)**, **Large Language Models (LLM)**, and **Structured Data Analytics**, it helps users discover innovation opportunities, generate automated research reports, and perform deep PDF reading.

The project has evolved into a modern **Microservices Architecture**, featuring a decoupled frontend and backend, SQL database integration, and full Docker containerization.

### ✨ Key Features

* **🤖 AI-Powered RAG Search**: Semantic search over literature using FAISS vector database and Qwen (Tongyi Qianwen) LLM.
* **📊 Automated Research Reports**: Generates comprehensive analysis (Trend, Bottlenecks, Opportunities) using SQL aggregations and AI synthesis.
* **📄 Deep PDF Reading**: Upload individual PDF papers for chapter-level summarization and Q&A.
* **🗄️ Structured Data Management**:
* **Offline ETL**: `ai_extraction_for_RAG.py` uses AI to extract metadata (Research Type, Method, Domain) from raw CSVs.
* **SQL Database**: SQLite + SQLAlchemy for efficient data storage and complex querying.


* **🐳 Cloud-Native Deployment**: Fully Dockerized frontend (Streamlit) and backend (FastAPI) with Docker Compose orchestration.

### 🛠️ Tech Stack

| Component | Technology | Description |
| --- | --- | --- |
| **Frontend** | Streamlit | Interactive web UI for data visualization and chat. |
| **Backend** | FastAPI | High-performance RESTful API handling logic & DB access. |
| **Database** | SQLite + SQLAlchemy | Relational data storage and ORM. |
| **AI Core** | LangChain + DashScope | LLM orchestration and vector embeddings. |
| **Vector DB** | FAISS | Local vector store for fast similarity search. |
| **DevOps** | Docker & Docker Compose | Containerization and multi-container orchestration. |

### 📂 Project Structure

```text
Cross-innovation platform/
├── backend/                # FastAPI Backend
│   ├── main.py             # API Entry point
│   ├── database.py         # DB Connection
│   ├── models.py           # SQL Tables
│   ├── schemas.py          # Pydantic Models
│   └── rag_core.py         # LLM Logic
├── pages/                  # Streamlit Frontend Pages
├── utils/                  # Shared Utilities
├── output/                 # Processed Data (CSV)
├── ai_extraction_for_RAG.py# ETL Script (Offline)
├── init_db.py              # DB Migration Script
├── Dockerfile.backend      # Backend Image Config
├── Dockerfile.frontend     # Frontend Image Config
├── docker-compose.yml      # Orchestration Config
└── requirements.txt        # Python Dependencies

```

### 🚀 Quick Start (Docker) - Recommended

The easiest way to run the project is using Docker.

1. **Clone the repository**:
```bash
git clone <your-repo-url>
cd Cross-innovation-platform

```


2. **Configure Environment Variables**:
Create a `.env` file in the root directory:
```properties
DASHSCOPE_API_KEY="sk-your-api-key-here"

```


3. **Run with Docker Compose**:
```bash
docker compose up --build

```


4. **Access the Application**:
* **Frontend**: Open [http://localhost:8501](https://www.google.com/search?q=http://localhost:8501)
* **Backend API Docs**: Open [http://localhost:8000/docs](https://www.google.com/search?q=http://localhost:8000/docs)



### 💻 Local Development (Manual Setup)

If you prefer running it without Docker:

1. **Install Dependencies**:
```bash
pip install -r requirements.txt

```


2. **Initialize Database**:
(Ensure you have processed data in `output/wos_with_metadata_test.csv`)
```bash
python init_db.py

```


3. **Start Backend**:
```bash
uvicorn backend.main:app --reload

```


4. **Start Frontend** (in a new terminal):
```bash
streamlit run 主页.py

```



---

<a name="chinese-documentation"></a>

## 🇨🇳 中文文档

### 📖 项目简介

**跨领域创新文献分析平台 (Cross-Innovation Platform)** 是一个全栈 AI 应用，旨在帮助研究人员高效分析跨学科的学术文献。项目结合了 **检索增强生成 (RAG)**、**大语言模型 (LLM)** 和 **结构化数据分析** 技术，能够自动生成研报、发现技术机会，并提供深度 PDF 文献阅读功能。

该项目采用了现代化的 **微服务架构**，实现了前后端分离，集成了 SQL 数据库，并完全支持 Docker 容器化部署。

### ✨ 核心功能

* **🤖 AI 智能 RAG 检索**: 基于 FAISS 向量库和通义千问 (Qwen) 大模型，实现对文献库的语义搜索与问答。
* **📊 自动化研报生成**: 结合 SQL 聚合统计与 AI 深度分析，一键生成领域趋势、技术瓶颈与机会报告。
* **📄 PDF 深度精读**: 支持上传单篇 PDF 论文，自动提取摘要、章节细节，并进行针对性问答。
* **🗄️ 结构化数据治理**:
* **离线 ETL**: `ai_extraction_for_RAG.py` 脚本利用 AI 批量清洗原始 CSV，提取“研究方法”、“应用领域”等元数据。
* **SQL 数据库**: 使用 SQLite + SQLAlchemy 存储清洗后的数据，支持复杂的 SQL 查询与统计。


* **🐳 云原生部署**: 前端 (Streamlit) 与后端 (FastAPI) 均已容器化，通过 Docker Compose 一键编排启动。

### 🛠️ 技术栈

| 组件 | 技术 | 说明 |
| --- | --- | --- |
| **前端** | Streamlit | 交互式 Web 界面，负责数据可视化与用户交互。 |
| **后端** | FastAPI | 高性能异步 RESTful API，处理业务逻辑与数据库交互。 |
| **数据库** | SQLite + SQLAlchemy | 关系型数据库存储与 ORM 映射。 |
| **AI 核心** | LangChain + DashScope | 大模型调用编排与向量化处理。 |
| **向量库** | FAISS | 本地向量存储，用于 RAG 检索。 |
| **运维** | Docker & Docker Compose | 容器化封装与多容器服务编排。 |

### 📂 项目结构

```text
Cross-innovation platform/
├── backend/                # FastAPI 后端代码
│   ├── main.py             # API 启动入口
│   ├── database.py         # 数据库连接配置
│   ├── models.py           # SQL 表结构定义
│   ├── schemas.py          # Pydantic 数据模型
│   └── rag_core.py         # RAG 核心逻辑
├── pages/                  # Streamlit 前端页面
├── utils/                  # 通用工具函数
├── output/                 # 处理后的数据 (CSV)
├── ai_extraction_for_RAG.py# 数据预处理脚本 (离线运行)
├── init_db.py              # 数据库初始化/迁移脚本
├── Dockerfile.backend      # 后端镜像构建文件
├── Dockerfile.frontend     # 前端镜像构建文件
├── docker-compose.yml      # 服务编排配置
└── requirements.txt        # Python 依赖列表

```

### 🚀 快速开始 (Docker 方式) - 推荐

这是运行项目最简单、最标准的方式。

1. **克隆项目**:
```bash
git clone <your-repo-url>
cd Cross-innovation-platform

```


2. **配置环境变量**:
在项目根目录新建 `.env` 文件，填入你的 API Key：
```properties
DASHSCOPE_API_KEY="sk-这里填你的阿里云Key"

```


3. **启动服务**:
确保已安装 Docker Desktop，然后在终端运行：
```bash
docker compose up --build

```


4. **访问应用**:
* **前端页面**: 打开浏览器访问 [http://localhost:8501](https://www.google.com/search?q=http://localhost:8501)
* **后端文档**: 打开浏览器访问 [http://localhost:8000/docs](https://www.google.com/search?q=http://localhost:8000/docs)



### 💻 本地开发 (手动方式)

如果你想在本地调试代码而不使用 Docker：

1. **安装依赖**:
```bash
pip install -r requirements.txt

```


2. **初始化数据库**:
(请确保 `output/` 目录下已有 AI 处理过的 `wos_with_metadata_test.csv` 文件)
```bash
python init_db.py

```


3. **启动后端**:
```bash
uvicorn backend.main:app --reload

```


4. **启动前端** (打开新的终端窗口):
```bash
streamlit run 主页.py

```



---

### 📧 Contact

If you have any questions, feel free to reach out or submit an issue.
如有任何问题，欢迎联系或提交 Issue。