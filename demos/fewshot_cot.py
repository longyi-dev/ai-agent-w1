# -*- coding: utf-8 -*-
"""
fewshot_cot.py · W2 D9（12-08）
对应知识卡：02-LLM核心/Prompt工程

这个文件干什么：对比三种 prompt 写法——A 纯指令 / B few-shot(3个示例) / C CoT(分步指令)，
               在同一批养生输入上的效果差异。
为什么做：验证"示例 vs 规则，模型听谁的"——B 的 3 个示例都是一行内①②③，
         输出 10/10 跟着走；A/C 没示例就排版自由。示例错比规则错危害大。
跑起来：python demos/fewshot_cot.py（先在 .env 放好 key）
会看到：A/B/C 各 10 段输出，每段标了版本和条数（共 30 段）。
"""
import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"),
                base_url="https://api.deepseek.com/v1")

A = """把输入的养生原文改写成大白话，200字以内。先一句总结，再列3条要点。"""

B = """把输入的养生原文改写成大白话，200字以内。先一句总结，再列3条要点。
    
示例1:
    输入：藏得越深，来年春天身体才有足够的底气生发
    输出：收敛得越好，到明年春天身体的底气越足。要点：①注意节气对身体的影响 ②适时养生 ③顺应自然
    
示例2:
    输入：冬天很多人第一反应是进补羊肉，但如果本身就口干舌燥、容易上火，盲目吃温燥的东西反而火上浇油
    输出：冬天进补要看体质，易上火体质不能乱吃温燥的食物。要点：①辩体质 ②选对应体质合适的食材 ③不要盲目听信广告
    
示例3：
    输入：受凉初期脖子发紧、手脚发凉的人，可以煮点姜枣茶散散寒；如果是暖气房里干咳嗓子痒，雪梨加一小片陈皮煮水更合适
    输出：受凉初期和待在暖气房导致的喉咙不舒服调理的方法不同。要点：①前者煮姜枣茶散散寒 ②后者雪梨加一小片陈皮煮水清燥热 ③具体情况具体分析"""

C = """把输入的养生原文改写成大白话，200字以内。先一句总结，再列3条要点。 
    先理解原文讲了什么，再提炼关键信息，最后按格式输出。"""

with open("demos/test_inputs.json",encoding="utf-8") as f:
    test_inputs = json.load(f)

for name,prompt in[("A",A),("B",B),("C",C)]:
    for i, test in enumerate(test_inputs):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role":"user","content":prompt +"\n\n输入:" +test}]
        ) 
        print(f"---{name}第{i+1}条---") 
        print(resp.choices[0].message.content)  