# -*- coding: utf-8 -*-
"""
ask.py · W1 D4（12-02）
对应知识卡：01-地基/Python最小必要集 · 01-地基/第一次调用LLM-API（input 前置）

这个文件干什么：问用户的名字和年龄，算出明年几岁。
跑起来：python demos/ask.py
会看到（输入梁毅、46 时）：
    你叫什么？梁毅
    你几岁？46
    你好,梁毅
    明年你 47 岁

踩过的坑（D4 核心）：
1. print("你好,name") —— name 在引号里 → 打印出"name"这四个字，不是梁毅
2. age + 1 不转类型 → TypeError: can only concatenate str (not "int") to str
"""

# input() 会打印提示语，然后**停下来等你输入**——这叫"阻塞"
# 关键：input() 拿到的永远是字符串！哪怕你输入的是 46，它也是 "46"（文字）
name = input("你叫什么？")
age = input("你几岁？")

# f-string：{name} 会被变量的值替换
# 注意逗号在引号里面（"你好,"），所以输出是"你好,梁毅"
print(f"你好,{name}")

# int(age) 把文字 "46" 转成数字 46，才能做加法
# 去掉 int() 会报 TypeError——文字不能加数字
# 括号数一下：int(age) 一开一闭，外面不要多包
print("明年你", int(age) + 1, "岁")
