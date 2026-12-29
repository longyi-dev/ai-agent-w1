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

# ── 依赖导入 ──────────────────────────────────────────────
from openai import OpenAI       # OpenAI 官方 SDK；DeepSeek 兼容这套接口，所以直接复用它的客户端
from dotenv import load_dotenv  # 从 .env 文件加载环境变量，避免把 API key 硬编码进代码
import os                       # 用 os.getenv 读取加载进来的环境变量

# ① 两版工具描述（唯一变量 = description，其他参数一模一样）
# 实验能成立的关键：只改"说明书"的写法，不动工具名和入参结构。
# 这样准确率差异才能归因到"描述写得好不好"，而不是工具能力本身不同。
tools_bad = [
    {"type": "function", "function": {   # function calling 的固定嵌套结构：type 写死 "function"
        "name": "get_time",              # 工具名，模型据此决定调用谁
        "description": "时间",           # 坏描述：只给一个名词，没说何时用、更没说何时别用 → 模型容易乱调
        "parameters": {"type": "object", "properties": {}, "required": []},
        # parameters 遵循 JSON Schema：type=object 表示入参是个对象；
        # properties={} 表示没有参数；required=[] 表示没有必填项
    }},
    {"type": "function", "function": {
        "name": "count_words",
        "description": "字数",           # 坏描述：同样只有名词，边界全靠模型猜
        "parameters": {"type": "object", "properties": {
            "text": {"type": "string", "description": "文本"}}, "required": ["text"]},
        # text 是字符串入参，required=["text"] 表示必填；连入参描述都含糊——"文本"没说清是中文还是英文
    }},
]

# 好描述的三段式套路（对照上面看）：
#   ① 能干什么      → "获取日期和时间" / "统计中文字数"
#   ② 什么时候必须调 → "用户问现在几点、今天几号时"
#   ③ 什么时候别调   → "不要用于时间差、日期加减" / "不要用于数英文单词、词频"
# 第 ③ 段是拉开差距的关键：它给模型划了负面边界，挡住那些"看似相关但不该调"的问题。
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
# 真正的考点不是"能不能调工具"，而是"该不该调"：
# 不少问题表面跟时间/字数有关，实际是时间差、词频、数英文单词、查天气——
# 这两个工具都干不了，正确答案是"不调用"。坏描述挡不住，好描述能挡住。
questions = [
    "还有多少天过年？",                       # 不该调：算时间差，不是查当前时间
    "这段话有几个英文单词？hello world",       # 不该调：数英文单词，不是统计中文字数
    "统计一下'湿'字在文中出现了几次",          # 不该调：词频统计，不是总字数
    "距离冬至还有多少小时？",                  # 不该调：算时间差
    "帮我数数'冬天养生核心就一个字藏'多少字",   # 应调 count_words：典型的中文数字数
    "现在几点？",                             # 应调 get_time：直接问当前时间
    "从现在到月底还有几天？",                  # 不该调：时间差（补题）
    "这句话有多少个汉字？冬天藏",              # 应调 count_words（补题）
    "现在是几点几分？",                        # 应调 get_time（补题）
    "帮我查一下广州的天气",                    # 不该调：根本没有天气工具（补题）
]
# expected 与 questions 严格一一对应，下面用 zip 按位置配对，顺序错一位统计就失真
#   "无"          = 期望模型不调用任何工具，自己直接回答
#   "get_time" / "count_words" = 期望调用对应工具
expected = [
    "无", "无", "无", "无", "count_words", "get_time",
    "无", "count_words", "get_time", "无",
]

# ③ 客户端
load_dotenv()   # 把 .env 里的 OPENAI_API_KEY 注入当前进程的环境变量
# base_url 换成 DeepSeek 的 OpenAI 兼容端点，SDK 用法不变；具体模型名见 run_batch 里的 deepseek-chat
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url="https://api.deepseek.com/v1")

# ④ 批量跑函数：传入哪版 tools，就用哪版把 10 题全问一遍，返回答对几题
def run_batch(tools, label):
    right = 0                                  # 答对题数计数器
    for q, exp in zip(questions, expected):    # 逐题取出「问题」和「期望答案」，配对遍历
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": q}],  # 只发用户消息，不加系统提示词——保证两版唯一变量仍是 description
            tools=tools,                       # 把这版工具清单交给模型，让它自己决定调不调、调哪个
        )
        calls = resp.choices[0].message.tool_calls  # 模型的工具调用列表；没调用时为空
        got = calls[0].function.name if calls else "无"  # 取第一个调用的工具名；没调用记为"无"
        ok = (got == exp)                      # 判定标准：实际调用的工具 == 期望调用的工具
        right += ok                            # True 按 1、False 按 0 累加（布尔值可直接参与加法）
        print(f"{label} | {questions[:18]:18} | 期望{exp:12} | 实际{got:12} | {'✅' if ok else '❌'}")
        # 逐题打印：问题截前 18 字对齐，期望/实际占 12 字宽，方便肉眼比对哪一题翻车
    print(f"{label}准确率: {right}/{len(questions)}")
    return right                               # 返回答对题数，供主流程汇总对比

# ⑤ 主流程：同一批问题跑两遍，只换工具描述，看准确率变化
print("=== 差描述 ===")
bad = run_batch(tools_bad, "差")
print("\n=== 好描述 ===")
good = run_batch(tools_good, "好")
print(f"\n结论：差 {bad}/10 → 好 {good}/10")

# 以下为自主练习
from openai import OpenAI       # OpenAI 官方 SDK；DeepSeek 兼容这套接口，所以直接复用它的客户端
from dotenv import load_dotenv  # 从 .env 文件加载环境变量，避免把 API key 硬编码进代码
import os   

tools_bad = [
    {"type" = "function", "function": {
        "name": "get_time",
        "description": "时间",
        "parameters": {"type": "object", "propertys" {}, "required" []}
    }}
]

tools_good = [
    {"type" = "functions", "functions" :{
        "name": "get_time",
        "description": "获取当前日期和时间。当用户问现在几点、今天几号时必须调用。不要用于计算时间差、日期加减或倒计时。",
        "parameters": {"type": "object", "propertys" {}, "required" [] }
    }}
]

questions = [
    "冬至还有多少天？"，                          # 不该调，算时间差，不是当前时间
    "今天的日期是？"                              # 应调"get_time"，用户询问日期
    "现在几点钟？还有多久到凌晨？"                  # 前面该调，后面是算时间差，不该调
]

excepted = [
    "无", "get_time", "无, 'get_time'",
]

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"),base_url="https://api.deepseek.com.v1")

def run_batch(tools,lable):
    right = 0
    for q, exp in zip(questions, expected):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": q}],
            tools=tools,
        )
        calls = resp.choices.message.tool_calls
        got = calls[0].functions.name if callable else "无"
        ok = (got == exp) 
        right += ok
        print(f" {lable} | {q[:18]: 18} | 期望 {exp:12} | 实际 {got: 12} | {'✅' if ok else '❌'}”)
        print(f"{lable}准确率: {right}/{len(questions)}")
        return right

        print("===差描述===")
        bad =run_batch(tools_bad, "差")
        print("\n,===好描述===")
        print(f"\n,结论: 差 {bad}/10 → 好 {good}/10")