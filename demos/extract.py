# -*- coding: utf-8 -*-
"""
extract.py ∙ W2 D11 (12-10)
对应知识卡：02-LLM核心/结构化输出与FunctionCalling

这个文件干什么：从养生文本里抽出结构化信息（标题/要点数/适合人群）,
               用 pydantic 校验，不合格就重试。
为什么做：验证"结构化输出三层可靠性"里的第三层——让模型按 schema 输出，
          比"prompt 里说只输出JSON"可靠得多。
跑起来:python demos/extact.py(先在 .env 放好 key)
会看到：抽取结果 + 校验是否通过 + 重试了几次。
"""
import json
from pydantic import BaseModel,ValidationError
from openai import OpenAI
from dotenv import load_dotenv
import os

# ① pydantic 模型：定义“合格数据长什么样” （我给，你读懂）
class ExtractResult(BaseModel):
    title: str
    key_points: list[str]   
    audience: str

# ② 客户端 （你昨天就敲过，手敲）
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"),
                base_url="https://api.deepseek.com/v1")

# ③ 带抽取的文本 （用你的真实素材）
text = """冬天运动最忌大汗淋漓，汗出多了反而泄阳气、伤津液。
散步、八段锦、太极拳这类微微出汗的程度就够了。
时间选在太阳出来之后、落山之前。"""

# ④ 抽取函数：调模型→解析→校验→失败重试 （核心，你手敲）

def extract(text, max_retry=2):
    for attempt in range(max_retry):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role":"user","content":
                "从文本抽取信息，只输出 JSON，字段名必须用英文 title/key_points/audience,不要解释。\n\n"
                f"{text}"
            }]
        )
        raw = resp.choices[0].message.content
        # ↓ 观察点：先看看模型到底吐出了什么 （跑通后删掉）
        print(f"第{attempt+1}次原始输出:",raw)

        try:
            data = json.loads(raw)           # 字符串 → 字典
            result = ExtractResult(**data)    # pydantic 校验
            return result,attempt + 1       # 成功：返回结果 + 用了几次  
        except (json.JSONDecodeError,ValidationError) as e:
            print(f"第{attempt+1}次不合格{e}")   # 失败 记下来，重试
    return None, max_retry

# ⑤ 主流程 （你手敲）
result, tries =extract(text)
print(f"抽取结果： {result}")
print(f"用了{tries}次")        