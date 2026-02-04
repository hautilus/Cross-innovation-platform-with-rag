import dashscope
import pandas as pd
from tqdm import tqdm
import time
import json
import os
import re
import toml  # 需要安装 pip install toml (如果没装，下面有备选方案)
from http import HTTPStatus

# ================= 配置区域 =================
MODEL = 'qwen-max'
INPUT_FILE = "data120.csv"  # 源文件名
OUTPUT_FILE = "wos_with_metadata_test.csv"  # 输出文件名


# ================= 1. 安全加载 API Key =================
def load_api_key():
    """
    尝试从 .streamlit/secrets.toml 读取密钥，
    这样保持和主项目配置一致，且不用硬编码。
    """
    secret_path = os.path.join(os.path.dirname(__file__), ".streamlit", "secrets.toml")

    # 尝试路径1：当前目录下的 .streamlit
    if not os.path.exists(secret_path):
        # 尝试路径2：上级目录下的 .streamlit (因为这个脚本在根目录，通常不需要这步，但为了健壮性)
        secret_path = os.path.join(os.path.dirname(__file__), "..", ".streamlit", "secrets.toml")

    try:
        # 尝试读取 TOML 文件
        with open(secret_path, "r", encoding="utf-8") as f:
            # 简单的手动解析，避免强制依赖 toml 库
            for line in f:
                if "api_key" in line and "=" in line:
                    # 提取引号中的内容
                    key = line.split("=")[1].strip().strip('"').strip("'")
                    return key
    except Exception as e:
        print(f"⚠️ 警告：无法读取配置文件 {secret_path}。错误: {e}")
        return None


# 配置 Key
api_key = load_api_key()
if api_key:
    dashscope.api_key = api_key
    print("✅ 已成功加载 API Key")
else:
    # 如果实在读不到，可以在这里临时填，但强烈建议去 secrets.toml 配置
    print("❌ 错误：未找到 API Key，请检查 .streamlit/secrets.toml")
    exit()


# ================= 2. 核心提示词构建 =================
def build_prompt(title, abstract):
    return f"""
You are an AI expert in academic literature analysis. Extract structured metadata from the given research paper information strictly following the required format.

[Paper Title]
{title}

[Abstract]
{abstract}

Please extract the following information in JSON format:

1. research_type (SINGLE choice):
["Theoretical Research", "Methodological Research", "Applied Research", "Experimental Study", 
"Systematic Review", "Case Study", "Survey Research", "Technical Report"]

2. research_purpose (MULTIPLE choices): 
Summarize main objectives using original wording

3. application_domain (MULTIPLE choices):
["Healthcare", "Education", "FinTech", "Industrial Manufacturing", "Smart Cities",
"Agriculture & Food", "Social Governance", "Energy & Environment", "Information Technology", "General"]

4. method_type (MULTIPLE choices):
["Experimental Design", "Case Study", "Quantitative Analysis", "Qualitative Analysis", 
"Simulation", "Survey", "Data Mining", "System Development", "Bibliometrics", "Mixed Methods"]

5. research_target (MULTIPLE choices):
["Individual Users", "Enterprises", "Algorithms", "Platforms", "Datasets", 
"Educational/Medical Institutions", "Social Phenomena", "Technological Innovations"]

Output STRICTLY in this JSON format:
{{
  "research_type": "",
  "research_purpose": [],
  "application_domain": [],
  "method_type": [],
  "research_target": []
}}
"""


# ================= 3. 数据提取与清洗 =================
def clean_json_response(text):
    """
    使用正则表达式提取第一个 {...} 包裹的内容，
    解决 AI 有时会在 JSON 前后加废话的问题。
    """
    try:
        # 寻找最外层的 {}
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            json_str = match.group()
            return json.loads(json_str)
        else:
            return None
    except:
        return None


def extract_metadata(title, abstract):
    prompt = build_prompt(title, abstract)
    try:
        response = dashscope.Generation.call(
            model=MODEL,
            prompt=prompt,
            temperature=0.1  # 降低随机性，结果更稳定
        )

        if response.status_code == HTTPStatus.OK:
            raw_response = response.output["text"].strip()

            # 优先尝试正则清洗
            data = clean_json_response(raw_response)

            if data:
                return data
            else:
                # 如果正则失败，尝试暴力清洗
                print(f"⚠️ 警告：正则解析失败，尝试暴力清洗...\nRaw: {raw_response[:50]}...")
                clean_text = raw_response.replace('```json', '').replace('```', '')
                return json.loads(clean_text)

        else:
            print(f"❌ API调用失败: {response.code} - {response.message}")
            return empty_metadata()

    except Exception as e:
        print(f"❌ 系统错误: {str(e)}")
        return empty_metadata()


def empty_metadata():
    return {
        "research_type": "",
        "research_purpose": [],
        "application_domain": [],
        "method_type": [],
        "research_target": []
    }


# ================= 4. 主处理流程 =================
def process_csv(input_filename, output_filename):
    # 1. 构建相对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(current_dir, input_filename)
    output_dir = os.path.join(current_dir, "output")
    output_path = os.path.join(output_dir, output_filename)

    # 2. 检查输入文件
    if not os.path.exists(input_path):
        print(f"❌ 错误：找不到输入文件 {input_path}")
        return

    print(f"📂 读取文件: {input_filename}")
    try:
        # 尝试读取，兼容编码
        try:
            df = pd.read_csv(input_path, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(input_path, encoding='gbk')
    except Exception as e:
        print(f"❌ 无法读取CSV: {e}")
        return

    # 3. 处理数据 (这里默认处理全部，或你可以改回 .head(120))
    # 建议先跑 5 条测试一下： test_df = df.head(5).copy()
    print(f"📊 数据总量: {len(df)} 条，开始处理...")

    # 为了防止 API 中途断开导致数据全丢，我们使用列表收集
    results = []

    # 这里的 tqdm 会显示进度条
    for index, row in tqdm(df.iterrows(), total=len(df), desc="AI Extracting"):
        title = str(row.get('Article Title', ''))
        abstract = str(row.get('Abstract', ''))

        # 跳过空数据
        if len(title) < 5 or len(abstract) < 10:
            results.append(empty_metadata())
            continue

        metadata = extract_metadata(title, abstract)
        results.append(metadata)

        # 速率限制：Qwen-max 通常限制较宽，但保险起见
        time.sleep(0.5)

        # 4. 合并结果
    meta_df = pd.DataFrame(results)
    final_df = pd.concat([df.reset_index(drop=True), meta_df.reset_index(drop=True)], axis=1)

    # 5. 保存结果
    os.makedirs(output_dir, exist_ok=True)
    try:
        final_df.to_csv(output_path, index=False, encoding='utf-8-sig')  # sig 解决 Excel 中文乱码
        print(f"\n✅ 处理完成！")
        print(f"💾 结果已保存至: {output_path}")
    except PermissionError:
        print(f"\n❌ 保存失败：文件 {output_path} 可能被打开了，请关闭后重试。")


if __name__ == '__main__':
    # 不需要写绝对路径了，直接写文件名
    process_csv(INPUT_FILE, OUTPUT_FILE)