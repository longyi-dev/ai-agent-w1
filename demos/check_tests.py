# -*- coding: utf-8 -*-
"""
check_tests.py · W2 D10（12-09）
对应知识卡：03-RAG/RAG评估

这个文件干什么：校验测试集 tests.json 的格式是否合格（数量/字段/无答案题比例）。
为什么做：Evals 起步——以后每次改测试集都跑它，用脚本判合格，不靠肉眼数。
跑起来：python demos/check_tests.py（在 ai-agent-w1 目录下）
会看到：✅ 校验通过 / ❌ 问题清单。

【整体结构：一条流水线，5 个块】
    ① 读入  →  把磁盘上的 tests.json 变成 Python 列表 tests
    ② 记账  →  建一个空列表 errors，专门攒"发现的问题"
    ③ 逐条  →  一条条检查，有问题就往 errors 里记一笔（这里顺便数无答案题）
    ④ 汇总  →  检查无答案题够不够 3 条，不够也记一笔
    ⑤ 出报告 → errors 空 = 全过 ✅；不空 = 把攒的问题全打印出来 ❌

【块与块怎么串起来】（这是理解的关键）
    tests.json（磁盘文件）
        ↓ ① json.load() 转换
    tests = [ {...}, {...}, ... ]   ← 21 个字典的列表
        ↓ ② 建 errors = [] 空账本
        ↓ ③ for 循环逐个检查 → 有问题就 errors.append(...)
        ↓ ④ 检查无答案数量 → 有问题也 errors.append(...)
    errors = ["问题1", "问题2", ...]
        ↓ ⑤ if errors: 判断账本空不空
    屏幕输出：✅ 通过 或 ❌ 所有问题

    一句话：①②③④ 都在往 errors 这个"账本"里记账，⑤ 只是最后翻账本念出来。

【读代码练习】逐行看懂后改一个实验：把"无答案 < 3"改成 <4，看它是否报错。
"""
import json  # 导入 Python 自带的 JSON 工具箱——json.load() 就在里面

# ── ① 读入测试集 ────────────────────────────────────────
# 为什么要先读入：后面所有检查都针对"内存里的数据"，得先把磁盘文件搬进来。
# with open(...) as f 的好处：用完自动关文件，你不用自己写 f.close()。
# encoding="utf-8" 不能少——测试题里有中文，不写会乱码（这个坑你 W1 就见过）。
with open("demos/tests.json", encoding="utf-8") as f:
    tests = json.load(f)  # json.load = 把 JSON 文本 → Python 列表

# ── ② 建"问题账本" ──────────────────────────────────────
# 为什么要空列表：下面每发现一个问题就 append 进去，最后一次性报告。
# 好处：一次看全所有问题，而不是改一个跑一次、改一个跑一次。
errors = []

# ── ③ 检查总量（第一道门槛）──────────────────────────────
# 为什么先查总数：一条题都没有的话，下面的循环就白跑了——先卡住最基本的。
# len(tests) = 列表里有多少条；%d 是"填数字的坑"，把 len(tests) 填进去。
if len(tests) < 20:
    errors.append("总数 %d 条，不足 20" % len(tests))  # append = 往账本记一笔

# ── ④ 逐条检查字段（核心块）──────────────────────────────
# 这一块干两件事：① 检查每条题的字段齐不齐 ② 顺便数无答案题有几条。
# enumerate(tests, 1) 你 D9 用过——它给两个东西：i 是序号(1,2,3...)，t 是那一条题。
no_answer = 0  # 计数器，从 0 开始；下面每碰到一条无答案题就 +1
for i, t in enumerate(tests, 1):
    # 检查 question 有没有写。t.get("question") = 取这个字段，没有就返回空（不会报错）。
    # 为什么不用 t["question"]：那种写法字段不存在会直接崩，get() 更安全。
    if not t.get("question"):
        errors.append("第%d条缺 question" % i)

    # 分支：有答案题 和 无答案题，检查的规则不一样
    if t.get("type") == "无答案":
        no_answer += 1  # 数一条
        # 无答案题的 ground_truth 必须是空的——有答案就矛盾了
        if t.get("ground_truth"):
            errors.append("第%d条是无答案题但有 ground_truth" % i)
    else:
        # 有答案题反过来：ground_truth 必须有内容
        if not t.get("ground_truth"):
            errors.append("第%d条有答案题缺 ground_truth" % i)

    # 检查 type 是不是认识的类型。"not in [列表]" = 不在名单里 → 记一笔。
    if t.get("type") not in ["事实型", "操作型", "对比型", "判断型", "多跳", "多跳型", "无答案"]:
        errors.append("第%d条 type 不认识: %s" % (i, t.get("type")))

# ── ⑤ 检查无答案题数量（用上④数出来的结果）──────────────
# 这就是块与块的联系：④ 里 no_answer 数出来的值，这里才用。
# 为什么要求至少 3 条：太少测不出幻觉问题（你刚才费曼讲过的）。
if no_answer < 3:
    errors.append("无答案题只有 %d 条，至少 3 条" % no_answer)

# ── ⑥ 出报告（翻账本）───────────────────────────────────
# 前面 5 步都在往 errors 记账，这一步只是把账本念出来。
# if errors: 意思是"账本不空"——Python 里空列表算 False，有内容算 True。
if errors:
    print("❌ 发现问题:")
    for e in errors:  # 把账本里每一笔都打印出来
        print("  -", e)
else:
    # 账本是空的 → 全过。这里用到了 ③ 的 len(tests) 和 ④ 的 no_answer。
    print("✅ 校验通过: 共 %d 条, 无答案 %d 条" % (len(tests), no_answer))
