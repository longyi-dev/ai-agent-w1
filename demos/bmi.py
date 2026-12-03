# -*- coding: utf-8 -*-
"""
bmi.py · W1 D3（12-01）
对应知识卡：01-地基/Python最小必要集 · 03-RAG（无）

这个文件干什么：用身高体重算 BMI。
跑起来：python demos/bmi.py
会看到：梁毅 的 bmi 是 21.604938271604937

踩过的坑（都收进了报错速查卡）：
1. print(name,"的 bmi 是"，bmi) —— 中文逗号 U+FF0C → 代码符号必须英文
2. bmi weight /(height **2) —— 漏等号 → invalid syntax
3. weight = "70" —— 字符串不能除 → TypeError
"""

# 变量 = 贴了标签的盒子。= 是"把右边的值装进左边的盒子"
name = "梁毅"      # str 字符串：文字，必须加引号
height = 1.8       # float 浮点数：带小数点的数
weight = 70        # int 整数：不带小数点的数

# 算式：先算括号里的，再算括号外的
# ** 是乘方（height ** 2 = 身高 × 身高 = 3.24），不是乘以 2
# 注意：这里必须写 = 把结果存进 bmi，漏了就报 invalid syntax
bmi = weight /(height **2)

# f-string：引号前的 f 表示"花括号里的 {变量} 要被真实值替换"
# 所以 {name} 会变成"梁毅"，{bmi} 会变成算出来的数字
print(f"{name} 的 bmi 是 {bmi}")

# 想让小数短一点？用 round(bmi, 2) → 21.6
# print(f"{name} 的 bmi 是 {round(bmi, 2)}")
