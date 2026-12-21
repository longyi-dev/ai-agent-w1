from openai import OpenAI
from dotenv import load_dotenv
import os

tools_bad = [
    {"type": "function", "function": {
     "name": "count_words",
     "description": "字数",
     "parameters": {"type": "object", "properties":{
         "text": {"type": "string", "description": "文本"}},"required": ["text"]},

    }},     
]

tools_good = [
    {"type": "function", "function": {
        "name": "count_words",
        "description": "统计中文文本的字数（不含空格）。当用户要求数字数、统计篇幅时调用。不要用于数英文单词、统计某个词出现次数或计算字数以外的指标。",
        "parameters": {"type": "object", "properties": {
            "text": {"type": "string", "description": "要统计的中文文本"}}, "required":["text"]},
        }}
]
questions = [
    "数一下'我们是共产主义接班人'一共多少个字？",      # 调用 “count_word”
    "768976一共是多少个数字？",                     # 不调用 数数字不是统计中文字数
    "这段话有几个数字?春天养肝早睡早起.",                           # 不调用 这段话里没有数字
]

expected = [
    "count_words", "无", "无",
]

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url="https://api.deepseek.com/v1")
def run_batch(tools, label):
    right = 0
    for q, exp in zip(questions, expected):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": q}],
            tools=tools,
        )
        calls = resp.choices[0].message.tool_calls
        got = calls[0].function.name if calls else "无"
        ok = (got == exp)
        right += ok
        print(f"{label} | {q[:18]:18} | 期望{exp: 12} | 实际{got:12} | {'✅' if ok else '❌'}")
    print(f"{label}准确率:{right}/{len(questions)}") 
    return right

print("===差描述===")
bad = run_batch(tools_bad, "差")
print("\n===好描述===")
good = run_batch(tools_good,"好")
print(f"\n结论: 差 {bad}/10 → 好 {good}/10")

