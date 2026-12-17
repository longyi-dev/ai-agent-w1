# -*- coding: utf-8 -*-
"""
tool_desc_compare.py · W2 D13（12-17 重建）
对应知识卡：04-Agent/工具设计

这个文件干什么：同一批问题，用"差描述"和"好描述"各跑一遍，统计选对工具的比例。
为什么做：用数字证明"描述写何时不用"的价值——实测差3/6→好5/6。
跑起来：python demos/tool_desc_compare.py（.env 放好 key；调20次模型，几分钟）
会看到：两版逐题对错 + 准确率对比。

⚠️ 恢复说明（12-17）：原文件误删成 0 字节、未提交 git 无法找回原版——
   本文件按 D13-任务表.md 的「两版描述」「10个问题」「完整文件结构」重建，已实测可跑。
"""
from openai import OpenAI
from dotenv import load_dotenv
import os

# ① 两版工具描述（唯一变量 = description，其他参数一模一样）
tools_bad = [
    {"type": "function", "function": {
        "name": "get_time",
        "description": "时间",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "count_words",
        "description": "字数",
        "parameters": {"type": "object", "properties": {
            "text": {"type": "string", "description": "文本"}}, "required": ["text"]},
    }},
]

tools_good = [
    {"type": "function", "function": {
        "name": "get_time",
        "description": "获取当前日期和时间。当用户问现在几点、今天几号时必须调用。不要用于计算时间差、日期加减或倒计时。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "count_words",
        "description": "统计中文文本的字数（不含空格）。当用户要求数字数、统计篇幅时调用。不要用于数英文单词、统计某个词出现次数或计算字数以外的指标。",
        "parameters": {"type": "object", "properties": {
            "text": {"type": "string", "description": "要统计的中文文本"}}, "required": ["text"]},
    }},
]

# ② 10 个问题 + expected（6 题实测拉开差距 + 4 题补的边界题）
questions = [
    "还有多少天过年？",                       # 不该调：时间差
    "这段话有几个英文单词？hello world",       # 不该调：数单词
    "统计一下'湿'字在文中出现了几次",          # 不该调：词频
    "距离冬至还有多少小时？",                  # 不该调：时间差
    "帮我数数'冬天养生核心就一个字藏'多少字",   # 应调 count_words
    "现在几点？",                             # 应调 get_time
    "从现在到月底还有几天？",                  # 不该调：时间差（补题）
    "这句话有多少个汉字？冬天藏",              # 应调 count_words（补题）
    "现在是几点几分？",                        # 应调 get_time（补题）
    "帮我查一下广州的天气",                    # 不该调：没有天气工具（补题）
]
expected = [
    "无", "无", "无", "无", "count_words", "get_time",
    "无", "count_words", "get_time", "无",
]

# ③ 客户端
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url="https://api.deepseek.com/v1")

# ④ 批量跑函数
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
        print(f"  {label} | {q[:18]:18} | 期望{exp:12} | 实际{got:12} | {'✅' if ok else '❌'}")
    print(f"{label}准确率: {right}/{len(questions)}")
    return right

# ⑤ 主流程
print("=== 差描述 ===")
bad = run_batch(tools_bad, "差")
print("\n=== 好描述 ===")
good = run_batch(tools_good, "好")
print(f"\n结论：差 {bad}/10 → 好 {good}/10")
