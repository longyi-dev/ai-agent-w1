# -*- coding: utf-8 -*-
"""
level2.py · 地基练习（12-14）
对应知识卡：01-地基/Python语法白话对照表

这个文件干什么：练习 list 和 dict 的基本操作（DeepSeek 第2级练习1-3）——
               取元素/追加/长度、dict取值与.get默认值、list套dict两层取值与for循环。
为什么做：dict 和 list 套 dict 是 tool_call.py 里 tools 结构的原型——练熟了再看那段就不晕。
跑起来：python demos/level2.py
会看到：苹果/橘子/列表/长度/张三/None/北京/李四/张三李四王五。
"""
fruits = ["苹果","香蕉","橘子"]
print(fruits[0])   
print(fruits[-1])  
fruits.append("葡萄")
print(fruits)
print(len(fruits))

person = {"name": "张三", "age": 25}
print(person["name"])
print(person.get("city"))

print(person.get("city","北京"))

students = [
    {"name": "张三", "age": 18},
    {"name": "李四", "age": 20},
    {"name": "王五", "age": 19},
]
print(students[1]["name"])

for s in students:
    print(s["name"])
