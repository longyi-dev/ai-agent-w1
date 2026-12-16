# -*- coding: utf-8 -*-
"""
level4_annotated.py · 地基练习详细注释版（12-16）
对应知识卡：01-地基/Python语法白话对照表 · 01-地基/D13预习-四个新语法

这个文件干什么：和 level4.py 逻辑完全一样，但每一行为什么这么写都讲透——
               覆盖练习4（嵌套dict安全取值）+ 练习5（加工具+工具名列表）。
怎么用：对照你敲的 level4.py 读这份。
跑起来：python demos/level4_annotated.py（输出和 level4.py 一样）

════════════════════════════════════════════════════════
【三段各练什么】
① 嵌套dict三层连取 + 安全取值（.get备胎串三层）
② 写一个完整的工具 schema（add_tool）——dict 套 dict
③ 工具名列表——list 套 dict + for 循环 + 两层取值
════════════════════════════════════════════════════════
"""

# ══════════ 段①：嵌套 dict 三层连取 + 安全取值 ══════════
data = {"user": {"profile": {"city": "北京"}}}
# ↑ 花括号 {} 建字典，而且是"盒子里套盒子"：
#   外层格子 "user" 里装的是另一个字典 {"profile": {...}}
#   那个字典的 "profile" 格里又装一个字典 {"city": "北京"}
#   最里面才是 "city": "北京"

print(data["user"]["profile"]["city"])
# ↑ 三层连取 = 一层层往里剥（和昨天 students[1]["name"] 一样，多一层）：
#   第1步 data["user"]              → {"profile": {"city": "北京"}}
#   第2步        ["profile"]        → {"city": "北京"}
#   第3步                 ["city"]  → "北京"
#   全用方括号 + 名字（字典按名字取），一串写下来

data2 = {"user": {}}
# ↑ 这次 user 这格是**空盒子 {}**——里面什么都没有（模拟模型漏字段）

# print(data2["user"]["profile"]["city"])
# ↑ 这行被注释掉了（前面 #）——因为你 12-15 跑过它，会崩：
#   data2["user"] → {}（空盒子），再取 ["profile"] → KeyError: 'profile'
#   硬取 [] 遇到缺层就崩——这就是要"安全取值"的原因

city = data2.get("user", {}).get("profile", {}).get("city", "未知")
# ↑ 安全取值 = 每层用 .get() + 空盒子 {} 当备胎（你昨天 get 备胎的升级版）：
#   第1层 data2.get("user", {})       → user 存在，取出 {}（空盒子）
#   第2层        .get("profile", {})  → 空盒子里没 profile → 给 {} 顶上（不崩！）
#   第3层                 .get("city", "未知") → 还是没有 → 给 "未知"
#   结果 "未知"——程序降级运行，不崩
# ⚠️ 关键：每层都给 {} 当备胎，下一层拿到的是空盒子（不是"没有"），能继续取
print(city)   # 未知

# ══════════ 段②：写一个完整的工具 schema（add_tool）══════════
add_tool = {
    # ↑ 花括号建一个"工具登记表"
    "type": "function",
    # ↑ 冒号配对：type 这格是 "function"（告诉模型这是个函数工具）
    "function": {
        # ↑ 里面又套一个字典——"function" 这格装的是工具详情
        "name": "add",
        # ↑ 工具名：模型要调的就是这个名字
        "description": "两个数相加。当用户要求计算两个数之和时调用。",
        # ↑ 描述：写"何时用"——模型靠这句决定调不调（D13 的核心！）
        "parameters": {
            # ↑ 参数表：又套一层字典
            "type": "object",
            "properties": {
                # ↑ properties 里列出每个参数（花括号包住多个参数）
                "a": {"type": "number", "description": "第一个数"},
                # ↑ 参数 a：类型 number（数字），有描述
                "b": {"type": "number", "description": "第二个数"},
                # ↑ 参数 b：同上
            },
            "required": ["a", "b"],
            # ↑ 必填项列表：模型调用时必须传 a 和 b
        },
    },
}
print(add_tool["function"]["name"])
# ↑ 两层取值（你昨天练的）：
#   add_tool["function"] → 里层字典（工具详情）
#            ["name"]    → "add"
# 输出 add

# ── 你写这段时撞的 6 个错（复习时看这里）──
# 1. "funcction" → "function"（多了 c）
# 2. description 那行末尾缺逗号 → 下一行 parameters 必须隔开
# 3. "pbject" → "object"（拼错）
# 4. "properties": 后面缺 { → 要写成 "properties": {
# 5. "nuber" ×2 → "number"（拼错两次）
# 6. 全角逗号 ，→ 英文逗号 ,
# 全是手感层（拼写/标点）——核心结构你一次写对了

# ══════════ 段③：工具名列表（list 套 dict + for）══════════
get_time_tool = {"function": {"name": "get_time"}}
count_words_tool = {"function": {"name": "count_words"}}
# ↑ 两个"简化工具"——只放 name（练习重点是结构，不是完整 schema）
#   层次：外层字典 → "function" 格 → 里层字典 → "name" 格

all_tools = [get_time_tool, count_words_tool, add_tool]
# ↑ 方括号建列表，把三个工具放进去——这就是"list 套 dict"
#   也就是你 D12 tool_call.py 里 tools = [{...}, {...}] 的结构

for t in all_tools:
    print(t["function"]["name"])
# ↑ for 循环：依次把列表里每个工具放进变量 t，跑 3 次
#   每次 t["function"]["name"] 两层取值 → 工具名
#   缩进 4 格 = 这行属于 for（每次都跑）——你 D12 撞过缩进错
#   输出：get_time / count_words / add

"""════════════════════════════════════════════════════════
【复习自测】合上这份，讲出来：
1. 三层连取 data["user"]["profile"]["city"] ——每层各取什么？
2. 为什么 data2 硬取会崩，.get 串三层就不崩？（空盒子备胎）
3. get("profile", {}) 里的 {} 是什么角色？（下一层的"垫脚石"）
4. 工具 schema 里 description 写"何时用"给谁看？（模型，决定调不调）
5. all_tools 是什么结构？（list 套 dict）
6. for t in all_tools 里 t 每次是什么？（一个工具字典）

【你这两天撞的错，复习重点】
- 全角标点（，）——反复撞
- 拼写（funcction/pbject/nuber）
- 括号不闭合（properties 缺 {、漏最后 }]）
——全是手感层，核心结构从没写错过
════════════════════════════════════════════════════════"""
