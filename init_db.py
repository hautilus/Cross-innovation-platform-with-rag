import pandas as pd
import os
import ast
from backend.database import engine, Base, SessionLocal
from backend.models import Literature

# 1. 创建表结构 (如果没有的话)
Base.metadata.create_all(bind=engine)


def import_csv_to_sqlite(csv_path):
    # 检查文件是否存在
    if not os.path.exists(csv_path):
        print(f"❌ 错误：找不到文件 {csv_path}")
        return

    print(f"📂 正在读取 {csv_path}...")
    try:
        df = pd.read_csv(csv_path)
    except:
        df = pd.read_csv(csv_path, encoding='gbk')

    session = SessionLocal()

    print("🚀 开始导入数据到 SQLite...")
    count = 0
    for _, row in df.iterrows():
        # 数据清洗与映射
        lit = Literature(
            title=str(row.get('Article Title', 'Unknown')),
            authors=str(row.get('Authors', 'Unknown')),
            abstract=str(row.get('Abstract', '')),
            # 处理年份可能的空值或非数字
            year=int(row.get('Publication Year', 0)) if pd.notna(row.get('Publication Year')) else 0,
            source=str(row.get('Source Title', 'Unknown')),
            citations=int(row.get('Times Cited, WoS Core', 0)) if pd.notna(row.get('Times Cited, WoS Core')) else 0,

            # AI 字段 (直接存 CSV 里的字符串格式，读取时再解析)
            research_type=str(row.get('research_type', '')),
            research_purpose=str(row.get('research_purpose', '')),
            application_domain=str(row.get('application_domain', '[]')),
            method_type=str(row.get('method_type', '[]')),
            research_target=str(row.get('research_target', '[]'))
        )
        session.add(lit)
        count += 1

    session.commit()
    session.close()
    print(f"✅ 成功导入 {count} 条文献到 literature.db！")


if __name__ == "__main__":
    # 指向你的 AI 处理后的 CSV
    csv_file = "output/wos_with_metadata_test.csv"
    import_csv_to_sqlite(csv_file)