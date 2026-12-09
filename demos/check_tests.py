# -*- coding: utf-8 -*-
"""
check_tests.py · W2 D10（12-09）
对应知识卡：03-RAG/RAG评估

这个文件干什么：校验测试集 tests.json 的格式是否合格（数量/字段/无答案题比例）。
为什么做：Evals 起步——以后每次改测试集都跑它，用脚本判合格，不靠肉眼数。
跑起来：python demos/check_tests.py（在 ai-agent-w1 目录下）
会看到：✅ 校验通过 / ❌ 问题清单。

【读代码练习】逐行看懂后改一个实验：把"无答案 < 3"改成 <4，看它是否报错。
"""
import json

# ① 读入测试集
with open("demos/tests.json", encoding="utf-8") as f:
    tests = json.load(f)

errors = []

# ② 检查总量
if len(tests) < 20:
    errors.append("总数 %d 条，不足 20" % len(tests))

# ③ 逐条检查字段
no_answer = 0
for i, t in enumerate(tests, 1):
    if not t.get("question"):
        errors.append("第%d条缺 question" % i)
    if t.get("type") == "无答案":
        no_answer += 1
        if t.get("ground_truth"):
            errors.append("第%d条是无答案题但有 ground_truth" % i)
    else:
        if not t.get("ground_truth"):
            errors.append("第%d条有答案题缺 ground_truth" % i)
    if t.get("type") not in ["事实型", "操作型", "对比型", "判断型", "多跳", "多跳型", "无答案"]:
        errors.append("第%d条 type 不认识: %s" % (i, t.get("type")))

# ④ 检查无答案题数量
if no_answer < 3:
    errors.append("无答案题只有 %d 条，至少 3 条" % no_answer)

# ⑤ 出报告
if errors:
    print("❌ 发现问题:")
    for e in errors:
        print("  -", e)
else:
    print("✅ 校验通过: 共 %d 条, 无答案 %d 条" % (len(tests), no_answer))
