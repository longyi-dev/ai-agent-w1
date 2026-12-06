# -*- coding: utf-8 -*-
"""
chat.py · W1 D6（12-05 补做，原定 12-04）
对应知识卡：01-地基/第一次调用LLM-API

这个文件干什么：能连续对话的命令行 AI——多轮不失忆、流式输出、输入 exit 退出。
跑起来：python demos/chat.py（先在 .env 里放好 key）
验收：连续 5 轮不失忆 + 字逐个蹦 + exit 正常退出（2026-12-05 已通过）

从 D5 到 D6 的演进（复习时按这个顺序看）：
- D5：问一句答一句。messages 写死三条，模型靠"你把历史塞进去"才有记忆
- D6：把请求包进 while 循环，每轮把问答 append 回 messages——程序自动维护历史

历史版本速查（硬盘只留最新版，旧版在 git 里；这里列关键差异，复习不用敲 git show）：
- D5 版（commit 734959c）核心三行：
      messages = [{"role":"user","content":"用一句话解释..."}]   # 写死的历史
      resp = client.chat.completions.create(model=..., messages=messages)   # 非流式，一次性拿
      print(resp.choices[0].message.content)   # 直接打印完整回答
  → 跑一次就结束，没有循环、没有 append、没有 stream

- D6 版（当前，commit fced430）关键差异：
      ① messages = []                      # 空列表，不写死
      ② while True: + if q == "exit": break  # 循环 + 退出
      ③ messages.append(user消息) / append(assistant消息)  # 每轮自动维护历史
      ④ stream=True + for chunk in stream + print(d, end="", flush=True)  # 流式逐字
  → 想看 D5 完整原文：git show 734959c:demos/chat.py

核心理解：
模型本身没有记忆。它记得"梁毅、中医养生"，是因为你把历史全塞进 messages 了。
D6 做的事，就是让程序自动把每次问答追加进去。

踩过的坑（D6）：
- resp = create(...) 却写 for chunk in stream —— 变量名对不上 → NameError
- 把流式（for chunk）和非流式（resp.choices[0].message.content）两套写法缝一起 → 语法乱
- 命令里把终端提示符一起复制 → zsh parse error
- demos/chet.py —— chat 拼成 chet → 找不到文件
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

# load_dotenv() 读取项目根目录的 .env 文件，把 key 装进环境变量
# 没有这行，os.getenv("OPENAI_API_KEY") 拿到的是 None → 报 401
load_dotenv()

# client = 客户端，之后所有请求都通过它发
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),      # 从环境变量取 key，不写死在代码里
    base_url="https://api.deepseek.com/v1",  # 指向 DeepSeek；/v1 不能漏，http 要 https
)

# messages = 对话历史。空列表 = 从零开始，模型什么都不记得
messages = []

# while True = 无限循环，一直等用户输入；只有 break 能跳出
while True:
    q = input("你:")                         # input 拿到的是字符串，永远
    if q == "exit":                          # 输入 exit 时
        break                                # 跳出循环，程序结束

    # 把用户这句话加进历史（role=user 表示"这是人说的"）
    messages.append({"role": "user", "content": q})

    # 流式请求：stream=True 表示"一边生成一边发"，不是等全部生成完
    # 变量名必须叫 stream，下面 for chunk in stream 才能对上
    stream = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,                   # 每次都把完整历史发过去（记忆的真相）
        stream=True,                         # ★ 打开流式
    )

    answer = ""                              # 空字符串，准备把模型的话一块块拼起来
    for chunk in stream:                     # 模型生成一块，这里就收到一块
        d = chunk.choices[0].delta.content   # 取出这一块的文字
        if d:                                # 有些块是空的，跳过
            print(d, end="", flush=True)     # end="" 不换行、flush=True 立刻显示 → 字逐个蹦
            answer += d                      # 拼进完整回答，一会儿要存进历史

    print()                                  # 流式打完补一个换行，好看
    # 把模型的回答也加进历史（role=assistant）——下一轮它才记得自己说过什么
    messages.append({"role": "assistant", "content": answer})
