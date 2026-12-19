# -*- coding: utf-8 -*-
"""
tool_desc_independent.py · 自主练习（12-19，阿Ben按梁毅的思路修错）
对应知识卡：04-Agent/工具设计

这个文件干什么：梁毅独立设计的迷你实验——1 个工具、3 道题，差描述 vs 好描述对比。
为什么做：从"照着骨架敲"走向"自己设计"的第一步。
跑起来：python demos/tool_desc_independent.py（.env 放好 key）
会看到：两版逐题对错 + 准确率对比。

⚠️ 说明：这是按梁毅 12-19 独立写的版本修错后的文件——
   保留了你的思路（1 个工具 / 3 道题 / 你出的题），只改语法和变量名。
   每处修改在下面注释里标了"你原写 XX → 改成 XX"，方便对照。
"""
from openai import OpenAI
from dotenv import load_dotenv
import os

# ① 两版工具描述（唯一变量 = description）
# 你原写 {"type" = "function"} → 字典里用冒号 :，不是等号 =
# 你原写 "propertys" {} / "required" [] → 拼错 + 缺冒号，改成 "properties": {} / "required": []
tools_bad = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "时间",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]

tools_good = [
    {
        # 你原写 "type" = "functions" / "functions" : → 两处都拼错，改成 "type": "function" / "function": {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "获取当前日期和时间。当用户问现在几点、今天几号时必须调用。不要用于计算时间差、日期加减或倒计时。",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]

# ② 3 个问题 + expected
# 你原写：第1题行尾全角逗号；第2、3题行尾缺逗号 → 全改英文逗号
questions = [
    "冬至还有多少天？",              # 不该调：时间差
    "今天的日期是？",                # 应调 get_time
    "现在几点钟？还有多久到凌晨？",   # 应调 get_time（前半句问当前时间）
]
# 你原写 excepted → 改成 expected（下面用的是 expected，拼写要一致）
# 你原写第3题期望 "无, 'get_time'" → 改成 "get_time"
#   原因：一题只能有一个期望（模型要么调、要么不调）。这题模型会调 get_time 查当前时间。
expected = [
    "无", "get_time", "get_time",
]

# ③ 客户端
# 你原写 base_url="https://api.deepseek.com.v1" → .v1 改成 /v1（斜杠不是点）
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url="https://api.deepseek.com/v1")


# ④ 批量跑函数
# 你原写 run_batch(tools, lable) → lable 改成 label（拼写一致）
def run_batch(tools, label):
    right = 0
    for q, exp in zip(questions, expected):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": q}],
            tools=tools,
        )
        # 你原写 resp.choices.message → choices 是列表，要 choices[0]
        calls = resp.choices[0].message.tool_calls
        # 你原写 calls[0].functions.name if callable → function 不是 functions；callable 改成 calls
        got = calls[0].function.name if calls else "无"
        ok = (got == exp)
        right += ok
        # 你原写行尾全角引号 ” → 改成英文 "
        print(f" {label} | {q[:18]:18} | 期望 {exp:12} | 实际 {got:12} | {'✅' if ok else '❌'}")
    # 你原写 print(准确率) 和 return 缩进在 for 里 → 退出来（等 3 题跑完才算总准确率）
    print(f"{label}准确率: {right}/{len(questions)}")
    return right


# ⑤ 主流程（你原写这段缩进在函数里面，已退到最外层）
print("=== 差描述 ===")
bad = run_batch(tools_bad, "差")
print("\n=== 好描述 ===")
good = run_batch(tools_good, "好")
print(f"\n结论：差 {bad}/3 → 好 {good}/3")
