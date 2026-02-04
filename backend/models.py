from sqlalchemy import Column, Integer, String, Text, Float
from backend.database import Base


class Literature(Base):
    __tablename__ = "literatures"

    id = Column(Integer, primary_key=True, index=True)

    # 核心字段 (对应 CSV 的列)
    title = Column(Text, index=True)  # Article Title
    authors = Column(Text)  # Authors
    abstract = Column(Text)  # Abstract
    year = Column(Integer)  # Publication Year
    source = Column(String)  # Source Title
    citations = Column(Integer, default=0)  # Times Cited

    # AI 提取的字段 (存为字符串)
    research_type = Column(String)
    research_purpose = Column(Text)
    application_domain = Column(Text)  # 存 JSON 字符串
    method_type = Column(Text)  # 存 JSON 字符串
    research_target = Column(Text)