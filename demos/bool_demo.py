# -*- coding: utf-8 -*-
"""
bool_demo.py · W1 D7（12-06）
对应知识卡：01-地基/Python最小必要集 · 01-地基/第一次调用LLM-API

这个文件干什么：验证布尔（bool）的四个关键性质——比较产生布尔、类型是 bool、
True 底层是 1、if 判断的真相。

跑起来：python demos/bool_demo.py

为什么有这个文件：布尔是前 5 天唯一漏掉的一集（12 基本数据类型的布尔类型），
用户没看视频，改用费曼自测——先讲、再猜输出、再跑代码验证，自己纠错过关。
（过程原话存于知识库 10-我的笔记/2026-12-06-布尔费曼讲解.md）

预期输出：
    True
    False
    <class 'bool'>
    2
    False
"""

# == 是"判断相等"，判断完吐出一个布尔值：相等→True，不等→False
print(1 == 1)          # True  —— 1 等于 1
print(1 == 2)          # False —— 1 不等于 2

# type() 问"这是什么类型"——True 的类型是 bool（布尔）
print(type(True))      # <class 'bool'>

# 关键：bool 是 int 的子类，True 底层就是数字 1，False 就是 0
# 所以 True + 1 = 1 + 1 = 2 —— 跟 if 没有关系，这里没有 if
print(True + 1)        # 2

# 字符串和数字是两个物种，"abc" 当然不等于 "exit"
# 这个 False 就是 if q == "exit": break 里 if 拿到的东西——真/假决定走哪条路
print("abc" == "exit") # False
