# -*- coding: utf-8 -*-
"""
tool_call.py ∙ W2 D12 (12-11)
对应知识卡：02-LLM核心/结构化输出与FunctionCalling

这个文件干什么：定义 2 个工具（get_time/count_words）,炮筒完整调用链--
               模型发起调用 → 你的代码执行 → 结果回灌 → 模型生成最终回答。
为什么做：六步流程是所有 Agen 的地基。今天跑通它， W5 手写 Agent 就有了骨架。
跑起来：python demos/tool_call.py (先在 .env 放好key)
会看到：模型要不要调工具、调了哪个、你执行的效果、模型的最终回答。
"""
import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import os

# ① 工具的实际实现：就是普通 python 函数 
def get_time():
    """返回当前时间"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def  count_words(text):
    """数字数"""
    return len(text.replace(" ",""))

# ② 工具的 schema 描述： 告诉模型“有哪些工具、怎么调”
#    这坨 JSON 就是卡里说的“参数 schema”————模型靠 decription 决定调不调。
tools = [{
    "type": "function",
    "function":{
        "name": "get_time",
        "description": "获取当前的日期和时间。当用户问现在几点、今天日期时必须调用。",
        "parameters": {"type": "object","properties": {},"required":[]},
    },
}, {
    "type": "function",
    "function": {
        "name": "count_words",
        "description": "统计一段文档的字数 （不含空格）。 当用户要求数字数时调用。",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "要统计的文本"}},
            "required": ["text"],
        },
    },        
}]

# ③ 工具名 → 实际函数的映射表
available = {"get_time": get_time, "count_words": count_words}

# ④ 用户提问 + 第一次调模型
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"),
                base_url="https://api.deepseek.com/v1")

question = "现在几点了？另外帮我数一下这段话有几个字：冬天养生核心就一个字，藏。"
messages = [{"role": "user", "content": question}]

resp = client.chat.completions.create(
    model="deepseek-chat",
    messages=messages,
    tools=tools,
)

# ⑤ 检查模型想不想调工具，想调就执行 + 回灌 （核心中的核心）
msg =resp.choices[0].message
if msg.tool_calls:       #模型想调工具（第六步第3步：它只“说”，不执行）
    messages.append(msg) #把模型的“意图”也记进对话历史
    for tc in msg.tool_calls:
        name = tc.function.name
        args = json.loads(tc.function.arguments)
        #. [观察点] 看模型发起了什么调用 （跑通后可删）
        print(f"模型发起调用： {name}, 参数：{args}")

        result = available[name](**args)
        print(f"执行结果： {result}")

        messages.append({
            "role": "tool",
            "tool_call_id": tc.id,
            "content": str(result),
        })  

        # 六步第6步：带着工具结果再问一次模型，生成最终回答
    final = client.chat.completions.create(model="deepseek-chat",messages=messages)
    print("最终回答：", final.choices[0].message.content)
else:
    print("模型没调工具，直接回答：", msg.content)


# ⑥ (可选实验)把question 换成“1+1等于几？”再跑一次
# #  看模型是不是“不掉工具、直接回答”--理解它什么时候才用工具             

          









