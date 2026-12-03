# -*- coding: utf-8 -*-
"""
chat.py · W1 D5（12-03）
对应知识卡：01-地基/第一次调用LLM-API

这个文件干什么：第一次真正调用大模型（DeepSeek），并做三个实验。
跑起来：python chat.py（先在 .env 里放好 key）
当前状态：实验3——两轮对话，看模型记不记得上一轮。

三个实验的演进（你想复习时按这个顺序改回去试）：
1. temperature=0 vs 1.2：0 稳定（近义词抖动），1.2 句式乱变
2. 加 system 消息定人设：技术说明书口吻 → 街坊大妈口吻
3. 当前版本：user→assistant→user 三条消息，测"记忆"

踩过的坑：
- 中文逗号 U+FF0C（打完中文内容没切回英文输入法）
- role 写成 user 而不是 system，人设不生效
- 两条 dict 之间漏逗号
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

# 发一次请求：create = 创建一次对话补全
resp = client.chat.completions.create(
    model="deepseek-chat",       # 模型名，写错会返回空或 404
    messages=[                   # 对话历史：模型只看这里面的内容，本身没有记忆
        {"role": "user", "content": "我叫梁毅，我喜欢中医养生"},
        {"role": "assistant", "content": "好的，梁毅，我记住了"},  # 自己编的"历史回复"
        {"role": "user", "content": "我叫什么？我喜欢什么？"},    # 考它记不记得
    ],
    temperature=1.2,             # 0=保守稳定；1.2=大胆多变
)
# 取回答：choices[0] = 第一个候选答案；message.content = 文字内容
print(resp.choices[0].message.content)
